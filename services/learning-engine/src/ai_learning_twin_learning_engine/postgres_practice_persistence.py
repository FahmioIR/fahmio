from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime, timedelta
from typing import Any, Callable, Protocol

from pydantic import BaseModel, Field

from ai_learning_twin_learning_engine.adaptive_practice_evidence import (
    PRACTICE_EVIDENCE_SCHEMA_VERSION,
    PRACTICE_PERSISTENCE_CONTRACT_VERSION,
    PracticeAppendCommand,
    PracticeEvidenceRepository,
    PracticePersistenceConflictError,
    PracticeSessionSnapshot,
)


POSTGRES_PRACTICE_ADAPTER_VERSION = "m3-postgres-practice-adapter-0.1"

DIRECT_PII_FIELD_NAMES = {
    "name",
    "full_name",
    "first_name",
    "last_name",
    "email",
    "phone",
    "mobile",
    "address",
    "national_id",
    "national_code",
    "birthdate",
    "date_of_birth",
    "student_name",
    "teacher_name",
}


class PracticePersistenceInvariantError(RuntimeError):
    """Raised when persisted practice data violates the M3.1 contract."""


class PostgresPracticeAdapterSettings(BaseModel):
    retention_days: int = Field(ge=1, le=3650)
    statement_timeout_ms: int = Field(default=10_000, ge=100, le=120_000)


class CursorLike(Protocol):
    rowcount: int

    def execute(
        self,
        query: str,
        params: tuple[Any, ...] = (),
    ) -> Any:
        ...

    def fetchone(self) -> Any:
        ...

    def fetchall(self) -> list[Any]:
        ...


class ConnectionLike(Protocol):
    def cursor(self) -> CursorLike:
        ...

    def commit(self) -> None:
        ...

    def rollback(self) -> None:
        ...

    def close(self) -> None:
        ...


ConnectionFactory = Callable[[], ConnectionLike]


def _row_value(row: Any, key: str, index: int) -> Any:
    if isinstance(row, dict):
        return row[key]

    try:
        return row[key]
    except (TypeError, KeyError, IndexError):
        return row[index]


def _datetime_from_value(
    value: Any,
    *,
    name: str,
) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    else:
        parsed = datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        )

    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise PracticePersistenceInvariantError(
            f"{name} must be timezone-aware"
        )

    return parsed.astimezone(UTC)


def _optional_datetime_from_value(
    value: Any,
    *,
    name: str,
) -> datetime | None:
    if value is None:
        return None
    return _datetime_from_value(value, name=name)


def _json_array(value: Any) -> tuple[str, ...]:
    if isinstance(value, (list, tuple)):
        parsed = value
    else:
        parsed = json.loads(str(value))

    if not isinstance(parsed, list):
        raise PracticePersistenceInvariantError(
            "persisted JSON array must decode to a list"
        )

    return tuple(str(item) for item in parsed)


def _snapshot_from_row(row: Any) -> PracticeSessionSnapshot:
    return PracticeSessionSnapshot(
        session_id=str(_row_value(row, "session_id", 0)),
        learner_pseudonym=str(
            _row_value(row, "learner_pseudonym", 1)
        ),
        version=int(_row_value(row, "version", 2)),
        status=str(_row_value(row, "status", 3)),
        target_skill_id=str(
            _row_value(row, "target_skill_id", 4)
        ),
        mastery_probability=float(
            _row_value(row, "mastery_probability", 5)
        ),
        confidence=float(_row_value(row, "confidence", 6)),
        prerequisite_gaps=_json_array(
            _row_value(row, "prerequisite_gaps_json", 7)
        ),
        active_misconception_ids=_json_array(
            _row_value(
                row,
                "active_misconception_ids_json",
                8,
            )
        ),
        consecutive_incorrect=int(
            _row_value(row, "consecutive_incorrect", 9)
        ),
        consecutive_correct=int(
            _row_value(row, "consecutive_correct", 10)
        ),
        successful_retrievals=int(
            _row_value(row, "successful_retrievals", 11)
        ),
        next_review_due_at=_optional_datetime_from_value(
            _row_value(row, "next_review_due_at", 12),
            name="next_review_due_at",
        ),
        last_action_type=(
            None
            if _row_value(row, "last_action_type", 13) is None
            else str(_row_value(row, "last_action_type", 13))
        ),
        policy_version=str(
            _row_value(row, "policy_version", 14)
        ),
        updated_at=_datetime_from_value(
            _row_value(row, "updated_at", 15),
            name="updated_at",
        ),
    )


def _assert_no_direct_pii_fields(value: Any) -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = str(key).strip().lower()
            if normalized in DIRECT_PII_FIELD_NAMES:
                raise ValueError(
                    f"direct PII field is prohibited: {key}"
                )
            _assert_no_direct_pii_fields(child)
        return

    if isinstance(value, list):
        for child in value:
            _assert_no_direct_pii_fields(child)


def validate_practice_event_payload(
    value: Any,
) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("practice event payload must be an object")

    _assert_no_direct_pii_fields(value)

    required = {
        "schema_version",
        "contract_version",
        "event_id",
        "idempotency_key",
        "learner_pseudonym",
        "session_pseudonym",
        "sequence_no",
        "practice_item_id",
        "skill_id",
        "correct",
        "mastery_probability",
        "confidence",
        "misconception_ids",
        "action_type",
        "reason_code",
        "policy_version",
        "occurred_at",
        "source",
        "synthetic",
        "high_stakes_eligible",
        "production_eligible",
        "eligibility_reason",
    }

    missing = sorted(required - set(value))
    if missing:
        raise ValueError(
            "practice event is missing required fields: "
            + ", ".join(missing)
        )

    if value["schema_version"] != PRACTICE_EVIDENCE_SCHEMA_VERSION:
        raise ValueError("unexpected practice evidence schema version")

    if value["contract_version"] != PRACTICE_PERSISTENCE_CONTRACT_VERSION:
        raise ValueError("unexpected practice persistence contract version")

    if value["source"] != "adaptive_practice":
        raise ValueError("practice event source must be adaptive_practice")

    if value["high_stakes_eligible"] is not False:
        raise ValueError("practice event cannot be high-stakes eligible")

    if value["production_eligible"] is not False:
        raise ValueError("practice event cannot be production eligible")

    if (
        value["eligibility_reason"]
        != "teacher_review_pending_development_only"
    ):
        raise ValueError("unexpected practice eligibility reason")

    if not isinstance(value["sequence_no"], int) or value["sequence_no"] < 1:
        raise ValueError("sequence_no must be a positive integer")

    for numeric_name in ("mastery_probability", "confidence"):
        numeric = float(value[numeric_name])
        if not 0.0 <= numeric <= 1.0:
            raise ValueError(
                f"{numeric_name} must be between 0 and 1"
            )

    if not isinstance(value["misconception_ids"], list):
        raise ValueError("misconception_ids must be a list")

    for string_name in (
        "event_id",
        "idempotency_key",
        "learner_pseudonym",
        "session_pseudonym",
        "practice_item_id",
        "skill_id",
        "action_type",
        "reason_code",
        "policy_version",
    ):
        if not str(value[string_name]).strip():
            raise ValueError(f"{string_name} must not be empty")

    _datetime_from_value(
        value["occurred_at"],
        name="occurred_at",
    )

    return value


def canonical_practice_event_sha256(
    value: dict[str, Any],
) -> str:
    validated = validate_practice_event_payload(value)
    canonical = json.dumps(
        validated,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(
        canonical.encode("utf-8")
    ).hexdigest().upper()


class PostgresPracticeEvidenceRepository(
    PracticeEvidenceRepository
):
    def __init__(
        self,
        connection_factory: ConnectionFactory,
        settings: PostgresPracticeAdapterSettings,
    ) -> None:
        self._connection_factory = connection_factory
        self._settings = settings

    @property
    def adapter_version(self) -> str:
        return POSTGRES_PRACTICE_ADAPTER_VERSION

    def _set_statement_timeout(
        self,
        cursor: CursorLike,
    ) -> None:
        cursor.execute(
            """
            SELECT set_config('statement_timeout', %s, true)
            """,
            (f"{self._settings.statement_timeout_ms}ms",),
        )

    def _purge_after(
        self,
        updated_at: datetime,
    ) -> datetime:
        parsed = _datetime_from_value(
            updated_at,
            name="updated_at",
        )
        return parsed + timedelta(
            days=self._settings.retention_days
        )

    def create_session(
        self,
        snapshot: PracticeSessionSnapshot,
        *,
        idempotency_key: str,
    ) -> PracticeSessionSnapshot:
        if len(idempotency_key.strip()) < 12:
            raise ValueError(
                "idempotency_key must contain at least 12 characters"
            )

        if snapshot.updated_at is None:
            raise PracticePersistenceInvariantError(
                "practice snapshot updated_at is required"
            )

        connection = self._connection_factory()
        cursor = connection.cursor()

        try:
            self._set_statement_timeout(cursor)

            cursor.execute(
                """
                INSERT INTO alt_m3_practice_sessions (
                    session_id,
                    learner_pseudonym,
                    create_idempotency_key,
                    version,
                    status,
                    target_skill_id,
                    mastery_probability,
                    confidence,
                    prerequisite_gaps_json,
                    active_misconception_ids_json,
                    consecutive_incorrect,
                    consecutive_correct,
                    successful_retrievals,
                    next_review_due_at,
                    last_action_type,
                    policy_version,
                    updated_at,
                    purge_after
                )
                VALUES (
                    %s, %s, %s, %s, %s, %s,
                    %s, %s,
                    CAST(%s AS jsonb),
                    CAST(%s AS jsonb),
                    %s, %s, %s,
                    CAST(%s AS timestamptz),
                    %s, %s,
                    CAST(%s AS timestamptz),
                    CAST(%s AS timestamptz)
                )
                ON CONFLICT (create_idempotency_key)
                DO NOTHING
                RETURNING
                    session_id,
                    learner_pseudonym,
                    version,
                    status,
                    target_skill_id,
                    mastery_probability,
                    confidence,
                    prerequisite_gaps_json::text,
                    active_misconception_ids_json::text,
                    consecutive_incorrect,
                    consecutive_correct,
                    successful_retrievals,
                    next_review_due_at,
                    last_action_type,
                    policy_version,
                    updated_at
                """,
                (
                    snapshot.session_id,
                    snapshot.learner_pseudonym,
                    idempotency_key,
                    snapshot.version,
                    snapshot.status,
                    snapshot.target_skill_id,
                    snapshot.mastery_probability,
                    snapshot.confidence,
                    json.dumps(
                        list(snapshot.prerequisite_gaps),
                        ensure_ascii=False,
                        sort_keys=True,
                    ),
                    json.dumps(
                        list(snapshot.active_misconception_ids),
                        ensure_ascii=False,
                        sort_keys=True,
                    ),
                    snapshot.consecutive_incorrect,
                    snapshot.consecutive_correct,
                    snapshot.successful_retrievals,
                    snapshot.next_review_due_at,
                    snapshot.last_action_type,
                    snapshot.policy_version,
                    snapshot.updated_at,
                    self._purge_after(snapshot.updated_at),
                ),
            )

            row = cursor.fetchone()

            if row is None:
                cursor.execute(
                    """
                    SELECT
                        session_id,
                        learner_pseudonym,
                        version,
                        status,
                        target_skill_id,
                        mastery_probability,
                        confidence,
                        prerequisite_gaps_json::text,
                        active_misconception_ids_json::text,
                        consecutive_incorrect,
                        consecutive_correct,
                        successful_retrievals,
                        next_review_due_at,
                        last_action_type,
                        policy_version,
                        updated_at
                    FROM alt_m3_practice_sessions
                    WHERE create_idempotency_key = %s
                    """,
                    (idempotency_key,),
                )
                row = cursor.fetchone()

            if row is None:
                raise PracticePersistenceInvariantError(
                    "idempotent create did not return or resolve a session"
                )

            resolved = _snapshot_from_row(row)

            if resolved.session_id != snapshot.session_id:
                raise PracticePersistenceInvariantError(
                    "create idempotency key is bound to another session"
                )

            connection.commit()
            return resolved
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def load_session(
        self,
        session_id: str,
    ) -> PracticeSessionSnapshot | None:
        connection = self._connection_factory()
        cursor = connection.cursor()

        try:
            cursor.execute(
                """
                SELECT
                    session_id,
                    learner_pseudonym,
                    version,
                    status,
                    target_skill_id,
                    mastery_probability,
                    confidence,
                    prerequisite_gaps_json::text,
                    active_misconception_ids_json::text,
                    consecutive_incorrect,
                    consecutive_correct,
                    successful_retrievals,
                    next_review_due_at,
                    last_action_type,
                    policy_version,
                    updated_at
                FROM alt_m3_practice_sessions
                WHERE session_id = %s
                """,
                (session_id,),
            )
            row = cursor.fetchone()
            return None if row is None else _snapshot_from_row(row)
        finally:
            connection.close()

    def list_sessions_for_learner(
        self,
        learner_pseudonym: str,
        *,
        limit: int = 100,
    ) -> list[PracticeSessionSnapshot]:
        learner = str(learner_pseudonym).strip()

        if not learner:
            raise ValueError(
                "learner_pseudonym must not be empty"
            )

        if not 1 <= limit <= 100:
            raise ValueError(
                "limit must be between 1 and 100"
            )

        connection = self._connection_factory()
        cursor = connection.cursor()

        try:
            self._set_statement_timeout(cursor)
            cursor.execute(
                """
                SELECT
                    session_id,
                    learner_pseudonym,
                    version,
                    status,
                    target_skill_id,
                    mastery_probability,
                    confidence,
                    prerequisite_gaps_json::text,
                    active_misconception_ids_json::text,
                    consecutive_incorrect,
                    consecutive_correct,
                    successful_retrievals,
                    next_review_due_at,
                    last_action_type,
                    policy_version,
                    updated_at
                FROM alt_m3_practice_sessions
                WHERE learner_pseudonym = %s
                ORDER BY updated_at DESC, session_id ASC
                LIMIT %s
                """,
                (learner, limit),
            )
            return [
                _snapshot_from_row(row)
                for row in cursor.fetchall()
            ]
        finally:
            connection.close()

    def append_evidence_and_update_snapshot(
        self,
        command: PracticeAppendCommand,
    ) -> PracticeSessionSnapshot:
        if command.next_snapshot.session_id != command.session_id:
            raise PracticePersistenceInvariantError(
                "next snapshot session_id does not match command"
            )

        if command.next_snapshot.version != command.expected_version + 1:
            raise PracticePersistenceInvariantError(
                "next snapshot version must equal expected_version + 1"
            )

        if command.next_snapshot.updated_at is None:
            raise PracticePersistenceInvariantError(
                "next practice snapshot updated_at is required"
            )

        raw_event = json.loads(command.event_json)
        event = validate_practice_event_payload(raw_event)

        if event["session_pseudonym"] != command.session_id:
            raise PracticePersistenceInvariantError(
                "event session pseudonym does not match command"
            )

        if event["idempotency_key"] != command.idempotency_key:
            raise PracticePersistenceInvariantError(
                "event idempotency key does not match command"
            )

        if event["sequence_no"] != command.next_snapshot.version:
            raise PracticePersistenceInvariantError(
                "event sequence must equal next snapshot version"
            )

        event_hash = canonical_practice_event_sha256(event)

        connection = self._connection_factory()
        cursor = connection.cursor()

        try:
            self._set_statement_timeout(cursor)

            cursor.execute(
                """
                SELECT
                    session_id,
                    version
                FROM alt_m3_practice_sessions
                WHERE session_id = %s
                FOR UPDATE
                """,
                (command.session_id,),
            )
            locked = cursor.fetchone()

            if locked is None:
                raise PracticePersistenceInvariantError(
                    "practice session does not exist"
                )

            current_version = int(
                _row_value(locked, "version", 1)
            )

            cursor.execute(
                """
                SELECT
                    session_id,
                    event_sha256
                FROM alt_m3_practice_events
                WHERE idempotency_key = %s
                """,
                (command.idempotency_key,),
            )
            existing_event = cursor.fetchone()

            if existing_event is not None:
                existing_session_id = str(
                    _row_value(
                        existing_event,
                        "session_id",
                        0,
                    )
                )
                existing_hash = str(
                    _row_value(
                        existing_event,
                        "event_sha256",
                        1,
                    )
                )

                if (
                    existing_session_id != command.session_id
                    or existing_hash != event_hash
                ):
                    raise PracticePersistenceInvariantError(
                        "idempotency key is bound to different practice evidence"
                    )

                cursor.execute(
                    """
                    SELECT
                        session_id,
                        learner_pseudonym,
                        version,
                        status,
                        target_skill_id,
                        mastery_probability,
                        confidence,
                        prerequisite_gaps_json::text,
                        active_misconception_ids_json::text,
                        consecutive_incorrect,
                        consecutive_correct,
                        successful_retrievals,
                        next_review_due_at,
                        last_action_type,
                        policy_version,
                        updated_at
                    FROM alt_m3_practice_sessions
                    WHERE session_id = %s
                    """,
                    (command.session_id,),
                )
                row = cursor.fetchone()

                if row is None:
                    raise PracticePersistenceInvariantError(
                        "idempotent practice event exists without session"
                    )

                connection.commit()
                return _snapshot_from_row(row)

            if current_version != command.expected_version:
                raise PracticePersistenceConflictError(
                    "practice session version conflict"
                )

            cursor.execute(
                """
                INSERT INTO alt_m3_practice_events (
                    event_id,
                    session_id,
                    idempotency_key,
                    sequence_no,
                    event_json,
                    event_sha256,
                    occurred_at,
                    purge_after
                )
                VALUES (
                    %s, %s, %s, %s,
                    CAST(%s AS jsonb),
                    %s,
                    CAST(%s AS timestamptz),
                    CAST(%s AS timestamptz)
                )
                """,
                (
                    event["event_id"],
                    command.session_id,
                    command.idempotency_key,
                    event["sequence_no"],
                    command.event_json,
                    event_hash,
                    event["occurred_at"],
                    self._purge_after(
                        _datetime_from_value(
                            event["occurred_at"],
                            name="occurred_at",
                        )
                    ),
                ),
            )

            cursor.execute(
                """
                UPDATE alt_m3_practice_sessions
                SET
                    version = %s,
                    status = %s,
                    target_skill_id = %s,
                    mastery_probability = %s,
                    confidence = %s,
                    prerequisite_gaps_json = CAST(%s AS jsonb),
                    active_misconception_ids_json = CAST(%s AS jsonb),
                    consecutive_incorrect = %s,
                    consecutive_correct = %s,
                    successful_retrievals = %s,
                    next_review_due_at = CAST(%s AS timestamptz),
                    last_action_type = %s,
                    policy_version = %s,
                    updated_at = CAST(%s AS timestamptz),
                    purge_after = CAST(%s AS timestamptz)
                WHERE session_id = %s
                  AND version = %s
                """,
                (
                    command.next_snapshot.version,
                    command.next_snapshot.status,
                    command.next_snapshot.target_skill_id,
                    command.next_snapshot.mastery_probability,
                    command.next_snapshot.confidence,
                    json.dumps(
                        list(command.next_snapshot.prerequisite_gaps),
                        ensure_ascii=False,
                        sort_keys=True,
                    ),
                    json.dumps(
                        list(
                            command.next_snapshot.active_misconception_ids
                        ),
                        ensure_ascii=False,
                        sort_keys=True,
                    ),
                    command.next_snapshot.consecutive_incorrect,
                    command.next_snapshot.consecutive_correct,
                    command.next_snapshot.successful_retrievals,
                    command.next_snapshot.next_review_due_at,
                    command.next_snapshot.last_action_type,
                    command.next_snapshot.policy_version,
                    command.next_snapshot.updated_at,
                    self._purge_after(
                        command.next_snapshot.updated_at
                    ),
                    command.session_id,
                    command.expected_version,
                ),
            )

            if cursor.rowcount != 1:
                raise PracticePersistenceConflictError(
                    "practice session changed during atomic update"
                )

            connection.commit()
            return command.next_snapshot
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def list_events(
        self,
        session_id: str,
    ) -> list[str]:
        connection = self._connection_factory()
        cursor = connection.cursor()

        try:
            cursor.execute(
                """
                SELECT event_json::text
                FROM alt_m3_practice_events
                WHERE session_id = %s
                ORDER BY sequence_no
                """,
                (session_id,),
            )
            return [
                str(_row_value(row, "event_json", 0))
                for row in cursor.fetchall()
            ]
        finally:
            connection.close()
