from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from typing import Any, Callable, Protocol

from pydantic import BaseModel, Field

from ai_learning_twin_learning_engine.persistence_contract import (
    AppendEvidenceCommand,
    DiagnosticSessionRepository,
    SessionSnapshot,
)
from ai_learning_twin_learning_engine.telemetry import (
    canonical_event_sha256,
    validate_telemetry_payload,
)

POSTGRES_ADAPTER_VERSION = "m2-postgres-adapter-0.1"


class PersistenceConflictError(RuntimeError):
    pass


class PersistenceInvariantError(RuntimeError):
    pass


class PostgresAdapterSettings(BaseModel):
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


def _to_json(value: Any) -> str:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def _set_local_statement_timeout(
    cursor: CursorLike,
    statement_timeout_ms: int,
) -> None:
    cursor.execute(
        """
        SELECT set_config('statement_timeout', %s, true)
        """,
        (f"{statement_timeout_ms}ms",),
    )


def _row_value(row: Any, key: str, index: int) -> Any:
    if isinstance(row, dict):
        return row[key]

    try:
        return row[key]
    except (TypeError, KeyError, IndexError):
        return row[index]


def _snapshot_from_row(row: Any) -> SessionSnapshot:
    return SessionSnapshot(
        session_id=str(_row_value(row, "session_id", 0)),
        learner_pseudonym=str(
            _row_value(row, "learner_pseudonym", 1)
        ),
        version=int(_row_value(row, "version", 2)),
        status=str(_row_value(row, "status", 3)),
        answered_item_ids=list(
            json.loads(
                str(
                    _row_value(
                        row,
                        "answered_item_ids_json",
                        4,
                    )
                )
            )
        ),
        mastery_json=str(_row_value(row, "mastery_json", 5)),
        algorithm_version=str(
            _row_value(row, "algorithm_version", 6)
        ),
        updated_at=str(_row_value(row, "updated_at", 7)),
    )


class PostgresDiagnosticSessionRepository(
    DiagnosticSessionRepository
):
    def __init__(
        self,
        connection_factory: ConnectionFactory,
        settings: PostgresAdapterSettings,
    ) -> None:
        self._connection_factory = connection_factory
        self._settings = settings

    @property
    def adapter_version(self) -> str:
        return POSTGRES_ADAPTER_VERSION

    def _purge_after(self, updated_at: str) -> str:
        parsed = datetime.fromisoformat(
            updated_at.replace("Z", "+00:00")
        )
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=UTC)

        return (
            parsed.astimezone(UTC)
            + timedelta(days=self._settings.retention_days)
        ).isoformat()

    def create_session(
        self,
        snapshot: SessionSnapshot,
        *,
        idempotency_key: str,
    ) -> SessionSnapshot:
        if len(idempotency_key) < 16:
            raise ValueError(
                "idempotency_key must contain at least 16 characters"
            )

        connection = self._connection_factory()
        cursor = connection.cursor()

        try:
            _set_local_statement_timeout(
                cursor,
                self._settings.statement_timeout_ms,
            )

            cursor.execute(
                """
                INSERT INTO alt_m2_diagnostic_sessions (
                    session_id,
                    learner_pseudonym,
                    create_idempotency_key,
                    version,
                    status,
                    answered_item_ids_json,
                    mastery_json,
                    algorithm_version,
                    updated_at,
                    purge_after
                )
                VALUES (
                    %s, %s, %s, %s, %s,
                    CAST(%s AS jsonb),
                    CAST(%s AS jsonb),
                    %s,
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
                    answered_item_ids_json::text,
                    mastery_json::text,
                    algorithm_version,
                    updated_at::text
                """,
                (
                    snapshot.session_id,
                    snapshot.learner_pseudonym,
                    idempotency_key,
                    snapshot.version,
                    snapshot.status,
                    _to_json(snapshot.answered_item_ids),
                    snapshot.mastery_json,
                    snapshot.algorithm_version,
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
                        answered_item_ids_json::text,
                        mastery_json::text,
                        algorithm_version,
                        updated_at::text
                    FROM alt_m2_diagnostic_sessions
                    WHERE create_idempotency_key = %s
                    """,
                    (idempotency_key,),
                )
                row = cursor.fetchone()

            if row is None:
                raise PersistenceInvariantError(
                    "idempotent create did not return or resolve a session"
                )

            resolved = _snapshot_from_row(row)

            if resolved.session_id != snapshot.session_id:
                raise PersistenceInvariantError(
                    "idempotency key is already bound to another session"
                )

            connection.commit()
            return resolved
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_session(
        self,
        session_id: str,
    ) -> SessionSnapshot | None:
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
                    answered_item_ids_json::text,
                    mastery_json::text,
                    algorithm_version,
                    updated_at::text
                FROM alt_m2_diagnostic_sessions
                WHERE session_id = %s
                """,
                (session_id,),
            )
            row = cursor.fetchone()
            return None if row is None else _snapshot_from_row(row)
        finally:
            connection.close()

    def append_evidence_and_update_snapshot(
        self,
        command: AppendEvidenceCommand,
    ) -> SessionSnapshot:
        if command.next_snapshot.session_id != command.session_id:
            raise PersistenceInvariantError(
                "next snapshot session_id does not match command session_id"
            )

        if command.next_snapshot.version != command.expected_version + 1:
            raise PersistenceInvariantError(
                "next snapshot version must equal expected_version + 1"
            )

        raw_event = json.loads(command.event_json)
        event = validate_telemetry_payload(raw_event)
        event_hash = canonical_event_sha256(event)

        connection = self._connection_factory()
        cursor = connection.cursor()

        try:
            _set_local_statement_timeout(
                cursor,
                self._settings.statement_timeout_ms,
            )

            cursor.execute(
                """
                SELECT
                    session_id,
                    version
                FROM alt_m2_diagnostic_sessions
                WHERE session_id = %s
                FOR UPDATE
                """,
                (command.session_id,),
            )
            locked = cursor.fetchone()

            if locked is None:
                raise PersistenceInvariantError(
                    "session does not exist"
                )

            current_version = int(
                _row_value(locked, "version", 1)
            )

            cursor.execute(
                """
                SELECT
                    session_id,
                    event_sha256
                FROM alt_m2_diagnostic_events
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
                    raise PersistenceInvariantError(
                        "idempotency key is bound to different evidence"
                    )

                cursor.execute(
                    """
                    SELECT
                        session_id,
                        learner_pseudonym,
                        version,
                        status,
                        answered_item_ids_json::text,
                        mastery_json::text,
                        algorithm_version,
                        updated_at::text
                    FROM alt_m2_diagnostic_sessions
                    WHERE session_id = %s
                    """,
                    (command.session_id,),
                )
                row = cursor.fetchone()

                if row is None:
                    raise PersistenceInvariantError(
                        "idempotent evidence exists without session"
                    )

                connection.commit()
                return _snapshot_from_row(row)

            if current_version != command.expected_version:
                raise PersistenceConflictError(
                    "diagnostic session version conflict"
                )

            cursor.execute(
                """
                INSERT INTO alt_m2_diagnostic_events (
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
                    event.event_id,
                    command.session_id,
                    command.idempotency_key,
                    event.sequence_no,
                    command.event_json,
                    event_hash,
                    event.occurred_at,
                    self._purge_after(event.occurred_at),
                ),
            )

            cursor.execute(
                """
                UPDATE alt_m2_diagnostic_sessions
                SET
                    version = %s,
                    status = %s,
                    answered_item_ids_json = CAST(%s AS jsonb),
                    mastery_json = CAST(%s AS jsonb),
                    algorithm_version = %s,
                    updated_at = CAST(%s AS timestamptz),
                    purge_after = CAST(%s AS timestamptz)
                WHERE session_id = %s
                  AND version = %s
                """,
                (
                    command.next_snapshot.version,
                    command.next_snapshot.status,
                    _to_json(
                        command.next_snapshot.answered_item_ids
                    ),
                    command.next_snapshot.mastery_json,
                    command.next_snapshot.algorithm_version,
                    command.next_snapshot.updated_at,
                    self._purge_after(
                        command.next_snapshot.updated_at
                    ),
                    command.session_id,
                    command.expected_version,
                ),
            )

            if cursor.rowcount != 1:
                raise PersistenceConflictError(
                    "diagnostic session changed during atomic update"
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
                FROM alt_m2_diagnostic_events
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
