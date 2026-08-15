from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from ai_learning_twin_learning_engine.adaptive_practice_evidence import (
    PracticeAppendCommand,
    PracticePersistenceConflictError,
    PracticeSessionSnapshot,
    build_practice_append_command,
    canonical_practice_event_json,
    new_practice_session,
    PracticeEvidence,
)
from ai_learning_twin_learning_engine.postgres_practice_persistence import (
    POSTGRES_PRACTICE_ADAPTER_VERSION,
    PostgresPracticeAdapterSettings,
    PostgresPracticeEvidenceRepository,
    PracticePersistenceInvariantError,
    canonical_practice_event_sha256,
    validate_practice_event_payload,
)


REPO_ROOT = Path(__file__).resolve().parents[3]
MIGRATION_PATH = (
    REPO_ROOT
    / "services"
    / "learning-engine"
    / "migrations"
    / "0002_m3_adaptive_practice_persistence.sql"
)
CONTRACT_PATH = (
    REPO_ROOT
    / "data"
    / "contracts"
    / "m3"
    / "adaptive-practice-postgres-persistence-v1.json"
)

NOW = datetime(2026, 8, 15, 12, 0, tzinfo=UTC)


def snapshot(version: int = 0) -> PracticeSessionSnapshot:
    return new_practice_session(
        session_id="ses_m32_12345678",
        learner_pseudonym="lrn_m32_12345678",
        target_skill_id="IR-MATH-G8-ALG-001",
        mastery_probability=0.55,
        confidence=0.45,
        now=NOW,
    ).__class__(
        **{
            **new_practice_session(
                session_id="ses_m32_12345678",
                learner_pseudonym="lrn_m32_12345678",
                target_skill_id="IR-MATH-G8-ALG-001",
                mastery_probability=0.55,
                confidence=0.45,
                now=NOW,
            ).__dict__,
            "version": version,
        }
    )


def evidence(
    *,
    event_id: str = "evt_m32_12345678",
    idempotency_key: str = "idem_m32_12345678",
    correct: bool = True,
    occurred_at: datetime | None = None,
) -> PracticeEvidence:
    return PracticeEvidence(
        event_id=event_id,
        idempotency_key=idempotency_key,
        practice_item_id="PRACTICE-ITEM-M32-001",
        correct=correct,
        mastery_probability=0.70,
        confidence=0.60,
        misconception_ids=(),
        occurred_at=occurred_at or (NOW + timedelta(minutes=1)),
        synthetic=True,
    )


def command(
    *,
    current: PracticeSessionSnapshot | None = None,
    item: PracticeEvidence | None = None,
) -> PracticeAppendCommand:
    return build_practice_append_command(
        current or snapshot(),
        item or evidence(),
    )


def event_payload() -> dict:
    current = snapshot()
    item = evidence()
    cmd = command(current=current, item=item)
    return json.loads(cmd.event_json)


class FakeCursor:
    def __init__(self, scripted_rows: list[object | None]) -> None:
        self.scripted_rows = list(scripted_rows)
        self.executed: list[tuple[str, tuple[object, ...]]] = []
        self.rowcount = 1

    def execute(
        self,
        query: str,
        params: tuple[object, ...] = (),
    ) -> None:
        self.executed.append((query, params))

    def fetchone(self) -> object | None:
        if not self.scripted_rows:
            return None
        return self.scripted_rows.pop(0)

    def fetchall(self) -> list[object]:
        return [
            row
            for row in self.scripted_rows
            if row is not None
        ]


class FakeConnection:
    def __init__(self, cursor: FakeCursor) -> None:
        self._cursor = cursor
        self.commits = 0
        self.rollbacks = 0
        self.closed = 0

    def cursor(self) -> FakeCursor:
        return self._cursor

    def commit(self) -> None:
        self.commits += 1

    def rollback(self) -> None:
        self.rollbacks += 1

    def close(self) -> None:
        self.closed += 1


def row_for_snapshot(version: int = 0) -> tuple[object, ...]:
    return (
        "ses_m32_12345678",
        "lrn_m32_12345678",
        version,
        "active",
        "IR-MATH-G8-ALG-001",
        0.55,
        0.45,
        "[]",
        "[]",
        0,
        0,
        0,
        None,
        None,
        "m3-adaptive-practice-rule-v0.1",
        NOW,
    )


def repository_with(
    rows: list[object | None],
) -> tuple[
    PostgresPracticeEvidenceRepository,
    FakeConnection,
    FakeCursor,
]:
    cursor = FakeCursor(rows)
    connection = FakeConnection(cursor)
    repository = PostgresPracticeEvidenceRepository(
        lambda: connection,
        PostgresPracticeAdapterSettings(retention_days=180),
    )
    return repository, connection, cursor


def test_contract_and_migration_are_fail_closed_and_isolated() -> None:
    contract = json.loads(
        CONTRACT_PATH.read_text(encoding="utf-8")
    )
    sql = MIGRATION_PATH.read_text(encoding="utf-8")

    assert contract["schema_version"] == "m3-postgres-practice-persistence-0.1"
    assert contract["adapter_version"] == POSTGRES_PRACTICE_ADAPTER_VERSION
    assert contract["provider_family"] == "postgresql"
    assert contract["live_database_provisioned"] is False
    assert contract["production_activation_allowed"] is False
    assert contract["retention_days"] is None
    assert contract["direct_pii_allowed"] is False
    assert contract["external_telemetry_export_enabled"] is False
    assert contract["m2_diagnostic_tables_reused"] is False

    assert "alt_m3_practice_sessions" in sql
    assert "alt_m3_practice_events" in sql
    assert "purge_after TIMESTAMPTZ NOT NULL" in sql
    assert "create_idempotency_key TEXT NOT NULL UNIQUE" in sql
    assert "idempotency_key TEXT NOT NULL UNIQUE" in sql
    assert "UNIQUE (session_id, sequence_no)" in sql
    assert "alt_m2_diagnostic_sessions" not in sql
    assert "alt_m2_diagnostic_events" not in sql


def test_adapter_requires_explicit_positive_retention_days() -> None:
    with pytest.raises(ValueError):
        PostgresPracticeAdapterSettings(retention_days=0)

    settings = PostgresPracticeAdapterSettings(retention_days=180)
    assert settings.retention_days == 180


def test_statement_timeout_uses_psycopg_safe_set_config() -> None:
    repository, _, cursor = repository_with([row_for_snapshot()])

    repository.create_session(
        snapshot(),
        idempotency_key="create_m32_12345678",
    )

    first_query, first_params = cursor.executed[0]
    assert "set_config('statement_timeout', %s, true)" in first_query
    assert "SET LOCAL statement_timeout = %s" not in first_query
    assert first_params == ("10000ms",)


def test_create_session_is_idempotent_by_create_key() -> None:
    repository, connection, cursor = repository_with(
        [row_for_snapshot()]
    )

    created = repository.create_session(
        snapshot(),
        idempotency_key="create_m32_12345678",
    )

    assert created.session_id == "ses_m32_12345678"
    assert repository.adapter_version == POSTGRES_PRACTICE_ADAPTER_VERSION
    assert connection.commits == 1
    assert connection.rollbacks == 0
    assert connection.closed == 1

    sql = "\n".join(query for query, _ in cursor.executed)
    assert "ON CONFLICT (create_idempotency_key)" in sql
    assert "alt_m3_practice_sessions" in sql
    assert "purge_after" in sql


def test_load_session_decodes_json_and_timestamps() -> None:
    repository, _, _ = repository_with([row_for_snapshot()])

    loaded = repository.load_session("ses_m32_12345678")

    assert loaded is not None
    assert loaded.session_id == "ses_m32_12345678"
    assert loaded.prerequisite_gaps == ()
    assert loaded.active_misconception_ids == ()
    assert loaded.updated_at == NOW


def test_append_requires_next_version_increment_by_one() -> None:
    repository, connection, _ = repository_with([])

    bad = PracticeAppendCommand(
        session_id="ses_m32_12345678",
        expected_version=0,
        idempotency_key="idem_m32_12345678",
        event_json=json.dumps(event_payload()),
        next_snapshot=snapshot(version=2),
    )

    with pytest.raises(PracticePersistenceInvariantError):
        repository.append_evidence_and_update_snapshot(bad)

    assert connection.commits == 0


def test_stale_version_rejected_before_event_insert() -> None:
    locked_row = {
        "session_id": "ses_m32_12345678",
        "version": 3,
    }
    repository, connection, cursor = repository_with(
        [locked_row, None]
    )

    with pytest.raises(PracticePersistenceConflictError):
        repository.append_evidence_and_update_snapshot(command())

    assert connection.rollbacks == 1
    sql = "\n".join(query for query, _ in cursor.executed)
    assert "FOR UPDATE" in sql
    assert "INSERT INTO alt_m3_practice_events" not in sql


def test_direct_pii_is_rejected_before_database_write() -> None:
    repository, _, cursor = repository_with([])
    payload = event_payload()
    payload["metadata"] = {
        "email": "prohibited@example.com",
    }

    cmd = command()
    poisoned = PracticeAppendCommand(
        session_id=cmd.session_id,
        expected_version=cmd.expected_version,
        idempotency_key=cmd.idempotency_key,
        event_json=json.dumps(payload),
        next_snapshot=cmd.next_snapshot,
    )

    with pytest.raises(ValueError, match="direct PII"):
        repository.append_evidence_and_update_snapshot(poisoned)

    assert cursor.executed == []


def test_duplicate_idempotency_key_must_match_same_event_hash() -> None:
    locked_row = {
        "session_id": "ses_m32_12345678",
        "version": 1,
    }
    existing_event = {
        "session_id": "ses_m32_12345678",
        "event_sha256": "0" * 64,
    }
    repository, connection, _ = repository_with(
        [locked_row, existing_event]
    )

    with pytest.raises(PracticePersistenceInvariantError):
        repository.append_evidence_and_update_snapshot(command())

    assert connection.rollbacks == 1


def test_matching_idempotent_replay_returns_persisted_session() -> None:
    payload = event_payload()
    event_hash = canonical_practice_event_sha256(payload)
    locked_row = {
        "session_id": "ses_m32_12345678",
        "version": 1,
    }
    existing_event = {
        "session_id": "ses_m32_12345678",
        "event_sha256": event_hash,
    }
    persisted = list(row_for_snapshot(version=1))
    persisted[5] = 0.70
    persisted[6] = 0.60
    persisted[10] = 1
    persisted[11] = 1
    persisted[12] = NOW + timedelta(days=3)
    persisted[13] = "PARALLEL_ITEM"
    persisted[15] = NOW + timedelta(minutes=1)

    repository, connection, cursor = repository_with(
        [locked_row, existing_event, tuple(persisted)]
    )

    replayed = repository.append_evidence_and_update_snapshot(
        command()
    )

    assert replayed.version == 1
    assert connection.commits == 1

    sql = "\n".join(query for query, _ in cursor.executed)
    assert "INSERT INTO alt_m3_practice_events" not in sql


def test_successful_append_is_one_transaction_and_updates_snapshot() -> None:
    locked_row = {
        "session_id": "ses_m32_12345678",
        "version": 0,
    }
    repository, connection, cursor = repository_with(
        [locked_row, None]
    )

    cmd = command()
    updated = repository.append_evidence_and_update_snapshot(cmd)

    assert updated.version == 1
    assert connection.commits == 1
    assert connection.rollbacks == 0
    assert connection.closed == 1

    sql = "\n".join(query for query, _ in cursor.executed)
    assert "INSERT INTO alt_m3_practice_events" in sql
    assert "UPDATE alt_m3_practice_sessions" in sql
    assert "AND version = %s" in sql


def test_list_events_orders_by_sequence() -> None:
    repository, _, cursor = repository_with(
        [('{"sequence_no":1}',), ('{"sequence_no":2}',)]
    )

    events = repository.list_events("ses_m32_12345678")

    assert events == ['{"sequence_no":1}', '{"sequence_no":2}']
    sql = "\n".join(query for query, _ in cursor.executed)
    assert "ORDER BY sequence_no" in sql


def test_event_hash_is_deterministic_and_fail_closed() -> None:
    payload = event_payload()

    first = canonical_practice_event_sha256(payload)
    second = canonical_practice_event_sha256(
        json.loads(
            json.dumps(payload, sort_keys=False)
        )
    )

    assert first == second
    assert len(first) == 64

    invalid = dict(payload)
    invalid["production_eligible"] = True

    with pytest.raises(ValueError):
        validate_practice_event_payload(invalid)
