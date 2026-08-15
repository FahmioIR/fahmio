from __future__ import annotations

import json
from pathlib import Path

import pytest

from ai_learning_twin_learning_engine.persistence_contract import (
    AppendEvidenceCommand,
    SessionSnapshot,
)
from ai_learning_twin_learning_engine.postgres_persistence import (
    POSTGRES_ADAPTER_VERSION,
    PersistenceConflictError,
    PersistenceInvariantError,
    PostgresAdapterSettings,
    PostgresDiagnosticSessionRepository,
)


REPO_ROOT = Path(__file__).resolve().parents[3]
MIGRATION_PATH = (
    REPO_ROOT
    / "services"
    / "learning-engine"
    / "migrations"
    / "0001_m2_diagnostic_persistence.sql"
)
CONTRACT_PATH = (
    REPO_ROOT
    / "data"
    / "contracts"
    / "m2"
    / "diagnostic-postgres-persistence-v1.json"
)


def snapshot(version: int = 0) -> SessionSnapshot:
    return SessionSnapshot(
        session_id="session-123",
        learner_pseudonym="lrn_1234567890abcdef",
        version=version,
        status="active",
        answered_item_ids=[],
        mastery_json="{}",
        algorithm_version="m2-bkt-info-gain-0.1",
        updated_at="2026-08-15T12:00:00+00:00",
    )


def event_payload() -> dict:
    return {
        "schema_version": "m2-diagnostic-telemetry-0.1",
        "event_id": "evt_1234567890abcdef",
        "idempotency_key": "idem_1234567890abcdef",
        "learner_pseudonym": "lrn_1234567890abcdef",
        "session_pseudonym": "ses_1234567890abcdef",
        "sequence_no": 1,
        "diagnostic_id": "IR-MATH-G8-DIAG-CH01-001",
        "skill_ids": ["IR-MATH-G8-SKILL-001"],
        "selected_option_index": 1,
        "correct": True,
        "predicted_correct_probability": 0.55,
        "algorithm_version": "m2-bkt-info-gain-0.1",
        "occurred_at": "2026-08-15T12:01:00+00:00",
        "source": "diagnostic_engine",
        "synthetic": False,
        "high_stakes_eligible": False,
    }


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
        "session-123",
        "lrn_1234567890abcdef",
        version,
        "active",
        "[]",
        "{}",
        "m2-bkt-info-gain-0.1",
        "2026-08-15T12:00:00+00:00",
    )


def test_contract_and_migration_are_fail_closed() -> None:
    contract = json.loads(
        CONTRACT_PATH.read_text(encoding="utf-8")
    )
    sql = MIGRATION_PATH.read_text(encoding="utf-8")

    assert contract["schema_version"] == "m2-postgres-persistence-0.1"
    assert contract["provider_family"] == "postgresql"
    assert contract["live_database_provisioned"] is False
    assert contract["retention_days"] is None
    assert (
        contract["requires_explicit_retention_policy_before_live_use"]
        is True
    )
    assert contract["direct_pii_allowed"] is False
    assert contract["external_telemetry_export_enabled"] is False
    assert "purge_after TIMESTAMPTZ NOT NULL" in sql
    assert "create_idempotency_key TEXT NOT NULL UNIQUE" in sql
    assert "idempotency_key TEXT NOT NULL UNIQUE" in sql


def test_adapter_requires_explicit_positive_retention_days() -> None:
    with pytest.raises(ValueError):
        PostgresAdapterSettings(retention_days=0)

    settings = PostgresAdapterSettings(retention_days=180)
    assert settings.retention_days == 180


def test_create_session_is_idempotent_by_create_key() -> None:
    cursor = FakeCursor([row_for_snapshot()])
    connection = FakeConnection(cursor)
    repository = PostgresDiagnosticSessionRepository(
        lambda: connection,
        PostgresAdapterSettings(retention_days=180),
    )

    created = repository.create_session(
        snapshot(),
        idempotency_key="create_1234567890abcdef",
    )

    assert created.session_id == "session-123"
    assert repository.adapter_version == POSTGRES_ADAPTER_VERSION
    assert connection.commits == 1
    assert connection.rollbacks == 0
    assert connection.closed == 1

    sql = "\n".join(query for query, _ in cursor.executed)
    assert "ON CONFLICT (create_idempotency_key)" in sql
    assert "purge_after" in sql


def test_append_requires_next_version_to_increment_by_one() -> None:
    cursor = FakeCursor([])
    connection = FakeConnection(cursor)
    repository = PostgresDiagnosticSessionRepository(
        lambda: connection,
        PostgresAdapterSettings(retention_days=180),
    )

    with pytest.raises(PersistenceInvariantError):
        repository.append_evidence_and_update_snapshot(
            AppendEvidenceCommand(
                session_id="session-123",
                expected_version=0,
                idempotency_key="idem_1234567890abcdef",
                event_json=json.dumps(event_payload()),
                next_snapshot=snapshot(version=2),
            )
        )

    assert connection.commits == 0


def test_append_rejects_stale_version_before_event_insert() -> None:
    locked_row = {
        "session_id": "session-123",
        "version": 3,
    }
    cursor = FakeCursor(
        [
            locked_row,
            None,
        ]
    )
    connection = FakeConnection(cursor)
    repository = PostgresDiagnosticSessionRepository(
        lambda: connection,
        PostgresAdapterSettings(retention_days=180),
    )

    next_snapshot = snapshot(version=2)

    with pytest.raises(PersistenceConflictError):
        repository.append_evidence_and_update_snapshot(
            AppendEvidenceCommand(
                session_id="session-123",
                expected_version=1,
                idempotency_key="idem_1234567890abcdef",
                event_json=json.dumps(event_payload()),
                next_snapshot=next_snapshot,
            )
        )

    assert connection.rollbacks == 1
    sql = "\n".join(query for query, _ in cursor.executed)
    assert "FOR UPDATE" in sql
    assert "INSERT INTO alt_m2_diagnostic_events" not in sql


def test_event_validation_rejects_direct_pii_before_database_write() -> None:
    cursor = FakeCursor([])
    connection = FakeConnection(cursor)
    repository = PostgresDiagnosticSessionRepository(
        lambda: connection,
        PostgresAdapterSettings(retention_days=180),
    )

    payload = event_payload()
    payload["metadata"] = {
        "email": "prohibited@example.com"
    }

    with pytest.raises(ValueError):
        repository.append_evidence_and_update_snapshot(
            AppendEvidenceCommand(
                session_id="session-123",
                expected_version=0,
                idempotency_key="idem_1234567890abcdef",
                event_json=json.dumps(payload),
                next_snapshot=snapshot(version=1),
            )
        )

    assert cursor.executed == []


def test_duplicate_idempotency_key_must_match_same_event_hash() -> None:
    locked_row = {
        "session_id": "session-123",
        "version": 1,
    }
    existing_event = {
        "session_id": "session-123",
        "event_sha256": "0" * 64,
    }

    cursor = FakeCursor(
        [
            locked_row,
            existing_event,
        ]
    )
    connection = FakeConnection(cursor)
    repository = PostgresDiagnosticSessionRepository(
        lambda: connection,
        PostgresAdapterSettings(retention_days=180),
    )

    with pytest.raises(PersistenceInvariantError):
        repository.append_evidence_and_update_snapshot(
            AppendEvidenceCommand(
                session_id="session-123",
                expected_version=0,
                idempotency_key="idem_1234567890abcdef",
                event_json=json.dumps(event_payload()),
                next_snapshot=snapshot(version=1),
            )
        )

    assert connection.rollbacks == 1

def test_statement_timeout_uses_set_config_for_psycopg_server_binding() -> None:
    cursor = FakeCursor([])

    from ai_learning_twin_learning_engine.postgres_persistence import (
        _set_local_statement_timeout,
    )

    _set_local_statement_timeout(cursor, 10_000)

    assert len(cursor.executed) == 1

    query, params = cursor.executed[0]

    assert "SELECT set_config('statement_timeout', %s, true)" in query
    assert "SET LOCAL statement_timeout" not in query
    assert params == ("10000ms",)


def test_create_session_uses_safe_statement_timeout_query() -> None:
    cursor = FakeCursor([row_for_snapshot()])
    connection = FakeConnection(cursor)
    repository = PostgresDiagnosticSessionRepository(
        lambda: connection,
        PostgresAdapterSettings(retention_days=180),
    )

    repository.create_session(
        snapshot(),
        idempotency_key="create_1234567890abcdef",
    )

    timeout_query, timeout_params = cursor.executed[0]

    assert "set_config('statement_timeout', %s, true)" in timeout_query
    assert timeout_params == ("10000ms",)


def test_append_path_uses_safe_statement_timeout_query() -> None:
    locked_row = {
        "session_id": "session-123",
        "version": 3,
    }

    cursor = FakeCursor(
        [
            locked_row,
            None,
        ]
    )
    connection = FakeConnection(cursor)
    repository = PostgresDiagnosticSessionRepository(
        lambda: connection,
        PostgresAdapterSettings(retention_days=180),
    )

    with pytest.raises(PersistenceConflictError):
        repository.append_evidence_and_update_snapshot(
            AppendEvidenceCommand(
                session_id="session-123",
                expected_version=1,
                idempotency_key="idem_1234567890abcdef",
                event_json=json.dumps(event_payload()),
                next_snapshot=snapshot(version=2),
            )
        )

    timeout_query, timeout_params = cursor.executed[0]

    assert "set_config('statement_timeout', %s, true)" in timeout_query
    assert timeout_params == ("10000ms",)

