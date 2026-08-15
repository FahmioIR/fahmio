from __future__ import annotations

import json
import os
import sqlite3
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ai_learning_twin_learning_engine.calibration import (
    CalibrationPoint,
    CalibrationReport,
    evaluate_calibration,
)
from ai_learning_twin_learning_engine.diagnostic_engine import (
    ALGORITHM_VERSION,
    DEFAULT_GUESS,
    DEFAULT_SLIP,
    DiagnosticNextRequest,
    DiagnosticNextResponse,
    MasteryBelief,
    bkt_update,
    default_curriculum_root,
    load_curriculum,
    select_next,
)

SESSION_SCHEMA_VERSION = "m2-diagnostic-session-store-0.1"


class DiagnosticSessionCreateRequest(BaseModel):
    student_id: str = Field(min_length=1)
    target_chapter_ids: list[str] = Field(default_factory=list)
    max_items: int = Field(default=20, ge=1, le=98)
    initial_mastery: dict[str, MasteryBelief] = Field(
        default_factory=dict
    )


class DiagnosticSessionAnswerRequest(BaseModel):
    item_id: str = Field(min_length=1)
    selected_option_index: int = Field(ge=0)
    expected_version: int = Field(ge=0)


class DiagnosticSessionState(BaseModel):
    session_id: str
    student_id: str
    status: str
    version: int
    answered_item_ids: list[str]
    mastery: dict[str, MasteryBelief]
    target_chapter_ids: list[str]
    max_items: int
    next: DiagnosticNextResponse
    created_at: str
    updated_at: str
    algorithm_version: str
    session_schema_version: str
    development_only: bool
    production_eligible: bool


class DiagnosticSessionEvent(BaseModel):
    sequence_no: int
    item_id: str
    selected_option_index: int
    correct: bool
    predicted_correct_probability: float
    prior_mastery: dict[str, MasteryBelief]
    updated_mastery: dict[str, MasteryBelief]
    created_at: str


class DiagnosticSessionEventsResponse(BaseModel):
    session_id: str
    events: list[DiagnosticSessionEvent]


class DiagnosticSessionCalibrationResponse(BaseModel):
    session_id: str
    report: CalibrationReport


def default_session_db_path() -> Path:
    configured = os.getenv("ALT_DIAGNOSTIC_SESSION_DB")
    if configured:
        return Path(configured).expanduser().resolve()

    return (
        Path.home()
        / ".ai-learning-twin"
        / "diagnostic-sessions.sqlite3"
    ).resolve()


def _utc_now() -> str:
    return datetime.now(UTC).isoformat()


def _beliefs_to_json(
    beliefs: dict[str, MasteryBelief],
) -> str:
    payload = {
        skill_id: belief.model_dump()
        for skill_id, belief in beliefs.items()
    }
    return json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def _beliefs_from_json(
    payload: str,
) -> dict[str, MasteryBelief]:
    raw = json.loads(payload)
    return {
        str(skill_id): MasteryBelief.model_validate(value)
        for skill_id, value in raw.items()
    }


def _json_list(value: list[str]) -> str:
    return json.dumps(
        list(value),
        ensure_ascii=False,
        separators=(",", ":"),
    )


def _open_db(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(
        db_path,
        timeout=10,
        isolation_level=None,
    )
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 10000")
    _ensure_schema(connection)
    return connection


def _ensure_schema(connection: sqlite3.Connection) -> None:
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS diagnostic_sessions (
            session_id TEXT PRIMARY KEY,
            student_id TEXT NOT NULL,
            status TEXT NOT NULL,
            version INTEGER NOT NULL,
            answered_item_ids_json TEXT NOT NULL,
            mastery_json TEXT NOT NULL,
            target_chapter_ids_json TEXT NOT NULL,
            max_items INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            algorithm_version TEXT NOT NULL,
            session_schema_version TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS diagnostic_session_events (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            sequence_no INTEGER NOT NULL,
            item_id TEXT NOT NULL,
            selected_option_index INTEGER NOT NULL,
            correct INTEGER NOT NULL,
            predicted_correct_probability REAL NOT NULL,
            prior_mastery_json TEXT NOT NULL,
            updated_mastery_json TEXT NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(session_id, sequence_no),
            FOREIGN KEY(session_id)
                REFERENCES diagnostic_sessions(session_id)
                ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS
            idx_diagnostic_session_events_session
        ON diagnostic_session_events(session_id, sequence_no);
        """
    )


def _request_from_row(
    row: sqlite3.Row,
) -> DiagnosticNextRequest:
    return DiagnosticNextRequest(
        student_id=str(row["student_id"]),
        answered_item_ids=list(
            json.loads(str(row["answered_item_ids_json"]))
        ),
        mastery=_beliefs_from_json(str(row["mastery_json"])),
        target_chapter_ids=list(
            json.loads(str(row["target_chapter_ids_json"]))
        ),
        max_items=int(row["max_items"]),
    )


def _row_to_state(
    row: sqlite3.Row,
    bundle: Any,
) -> DiagnosticSessionState:
    request = _request_from_row(row)
    next_result = select_next(bundle, request)

    return DiagnosticSessionState(
        session_id=str(row["session_id"]),
        student_id=str(row["student_id"]),
        status=str(row["status"]),
        version=int(row["version"]),
        answered_item_ids=list(request.answered_item_ids),
        mastery=request.mastery,
        target_chapter_ids=list(request.target_chapter_ids),
        max_items=int(request.max_items),
        next=next_result,
        created_at=str(row["created_at"]),
        updated_at=str(row["updated_at"]),
        algorithm_version=str(row["algorithm_version"]),
        session_schema_version=str(row["session_schema_version"]),
        development_only=bool(next_result.development_only),
        production_eligible=bool(next_result.production_eligible),
    )


def _predicted_correct_probability(
    prior_mastery: dict[str, MasteryBelief],
    skill_ids: list[str],
) -> float:
    if not skill_ids:
        mastery_probability = 0.5
    else:
        mastery_probability = sum(
            prior_mastery.get(
                skill_id,
                MasteryBelief(),
            ).probability
            for skill_id in skill_ids
        ) / len(skill_ids)

    probability = (
        mastery_probability * (1.0 - DEFAULT_SLIP)
        + (1.0 - mastery_probability) * DEFAULT_GUESS
    )

    return round(max(0.0, min(1.0, probability)), 6)


def create_diagnostic_session_router(
    curriculum_root: Path | None = None,
    db_path: Path | None = None,
) -> APIRouter:
    root = (curriculum_root or default_curriculum_root()).resolve()
    resolved_db = (db_path or default_session_db_path()).resolve()
    bundle = load_curriculum(str(root))

    router = APIRouter(
        prefix="/v2",
        tags=["m2-diagnostic-sessions"],
    )

    @router.post(
        "/diagnostic/sessions",
        response_model=DiagnosticSessionState,
    )
    def create_session(
        request: DiagnosticSessionCreateRequest,
    ) -> DiagnosticSessionState:
        session_id = str(uuid.uuid4())
        now = _utc_now()

        next_request = DiagnosticNextRequest(
            student_id=request.student_id,
            answered_item_ids=[],
            mastery=request.initial_mastery,
            target_chapter_ids=request.target_chapter_ids,
            max_items=request.max_items,
        )
        next_result = select_next(bundle, next_request)
        status = "completed" if next_result.stopped else "active"

        with _open_db(resolved_db) as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                connection.execute(
                    """
                    INSERT INTO diagnostic_sessions (
                        session_id,
                        student_id,
                        status,
                        version,
                        answered_item_ids_json,
                        mastery_json,
                        target_chapter_ids_json,
                        max_items,
                        created_at,
                        updated_at,
                        algorithm_version,
                        session_schema_version
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        session_id,
                        request.student_id,
                        status,
                        0,
                        _json_list([]),
                        _beliefs_to_json(request.initial_mastery),
                        _json_list(request.target_chapter_ids),
                        request.max_items,
                        now,
                        now,
                        ALGORITHM_VERSION,
                        SESSION_SCHEMA_VERSION,
                    ),
                )
                connection.execute("COMMIT")
            except Exception:
                connection.execute("ROLLBACK")
                raise

            row = connection.execute(
                """
                SELECT *
                FROM diagnostic_sessions
                WHERE session_id = ?
                """,
                (session_id,),
            ).fetchone()

        if row is None:
            raise RuntimeError("Created session could not be reloaded.")

        return _row_to_state(row, bundle)

    @router.get(
        "/diagnostic/sessions/{session_id}",
        response_model=DiagnosticSessionState,
    )
    def get_session(
        session_id: str,
    ) -> DiagnosticSessionState:
        with _open_db(resolved_db) as connection:
            row = connection.execute(
                """
                SELECT *
                FROM diagnostic_sessions
                WHERE session_id = ?
                """,
                (session_id,),
            ).fetchone()

        if row is None:
            raise HTTPException(
                status_code=404,
                detail="Diagnostic session not found.",
            )

        return _row_to_state(row, bundle)

    @router.post(
        "/diagnostic/sessions/{session_id}/answer",
        response_model=DiagnosticSessionState,
    )
    def answer_session(
        session_id: str,
        request: DiagnosticSessionAnswerRequest,
    ) -> DiagnosticSessionState:
        with _open_db(resolved_db) as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                row = connection.execute(
                    """
                    SELECT *
                    FROM diagnostic_sessions
                    WHERE session_id = ?
                    """,
                    (session_id,),
                ).fetchone()

                if row is None:
                    raise HTTPException(
                        status_code=404,
                        detail="Diagnostic session not found.",
                    )

                version = int(row["version"])
                if request.expected_version != version:
                    raise HTTPException(
                        status_code=409,
                        detail="Diagnostic session version conflict.",
                    )

                if str(row["status"]) != "active":
                    raise HTTPException(
                        status_code=409,
                        detail="Diagnostic session is not active.",
                    )

                current_request = _request_from_row(row)
                current_next = select_next(bundle, current_request)

                if current_next.stopped or current_next.item is None:
                    raise HTTPException(
                        status_code=409,
                        detail="Diagnostic session has no active item.",
                    )

                if request.item_id != current_next.item.id:
                    raise HTTPException(
                        status_code=409,
                        detail=(
                            "Answer must target the session's "
                            "currently selected diagnostic item."
                        ),
                    )

                diagnostic = bundle.diagnostics_by_id.get(
                    request.item_id
                )
                if diagnostic is None:
                    raise HTTPException(
                        status_code=404,
                        detail="Diagnostic item not found.",
                    )

                options = list(diagnostic["options_fa"])
                if request.selected_option_index >= len(options):
                    raise HTTPException(
                        status_code=422,
                        detail=(
                            "selected_option_index is outside "
                            "the item options."
                        ),
                    )

                correct = (
                    request.selected_option_index
                    == int(diagnostic["correct_option_index"])
                )

                prior_mastery = {
                    skill_id: belief.model_copy(deep=True)
                    for skill_id, belief
                    in current_request.mastery.items()
                }
                updated_mastery = {
                    skill_id: belief.model_copy(deep=True)
                    for skill_id, belief
                    in current_request.mastery.items()
                }

                for skill_id in diagnostic["skill_ids"]:
                    prior = updated_mastery.get(
                        skill_id,
                        MasteryBelief(),
                    )
                    updated_mastery[skill_id] = MasteryBelief(
                        probability=bkt_update(
                            prior.probability,
                            correct,
                        ),
                        evidence_count=prior.evidence_count + 1,
                    )

                answered = list(
                    dict.fromkeys(
                        [
                            *current_request.answered_item_ids,
                            request.item_id,
                        ]
                    )
                )

                next_request = DiagnosticNextRequest(
                    student_id=current_request.student_id,
                    answered_item_ids=answered,
                    mastery=updated_mastery,
                    target_chapter_ids=(
                        current_request.target_chapter_ids
                    ),
                    max_items=current_request.max_items,
                )
                next_result = select_next(bundle, next_request)
                next_status = (
                    "completed"
                    if next_result.stopped
                    else "active"
                )

                new_version = version + 1
                now = _utc_now()
                predicted_probability = (
                    _predicted_correct_probability(
                        prior_mastery,
                        list(diagnostic["skill_ids"]),
                    )
                )

                update_result = connection.execute(
                    """
                    UPDATE diagnostic_sessions
                    SET
                        status = ?,
                        version = ?,
                        answered_item_ids_json = ?,
                        mastery_json = ?,
                        updated_at = ?
                    WHERE session_id = ?
                      AND version = ?
                    """,
                    (
                        next_status,
                        new_version,
                        _json_list(answered),
                        _beliefs_to_json(updated_mastery),
                        now,
                        session_id,
                        version,
                    ),
                )

                if update_result.rowcount != 1:
                    raise HTTPException(
                        status_code=409,
                        detail=(
                            "Diagnostic session changed "
                            "during update."
                        ),
                    )

                connection.execute(
                    """
                    INSERT INTO diagnostic_session_events (
                        session_id,
                        sequence_no,
                        item_id,
                        selected_option_index,
                        correct,
                        predicted_correct_probability,
                        prior_mastery_json,
                        updated_mastery_json,
                        created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        session_id,
                        new_version,
                        request.item_id,
                        request.selected_option_index,
                        1 if correct else 0,
                        predicted_probability,
                        _beliefs_to_json(prior_mastery),
                        _beliefs_to_json(updated_mastery),
                        now,
                    ),
                )

                connection.execute("COMMIT")
            except Exception:
                connection.execute("ROLLBACK")
                raise

            updated_row = connection.execute(
                """
                SELECT *
                FROM diagnostic_sessions
                WHERE session_id = ?
                """,
                (session_id,),
            ).fetchone()

        if updated_row is None:
            raise RuntimeError("Updated session could not be reloaded.")

        return _row_to_state(updated_row, bundle)

    @router.get(
        "/diagnostic/sessions/{session_id}/events",
        response_model=DiagnosticSessionEventsResponse,
    )
    def session_events(
        session_id: str,
    ) -> DiagnosticSessionEventsResponse:
        with _open_db(resolved_db) as connection:
            session_row = connection.execute(
                """
                SELECT session_id
                FROM diagnostic_sessions
                WHERE session_id = ?
                """,
                (session_id,),
            ).fetchone()

            if session_row is None:
                raise HTTPException(
                    status_code=404,
                    detail="Diagnostic session not found.",
                )

            event_rows = connection.execute(
                """
                SELECT *
                FROM diagnostic_session_events
                WHERE session_id = ?
                ORDER BY sequence_no
                """,
                (session_id,),
            ).fetchall()

        events = [
            DiagnosticSessionEvent(
                sequence_no=int(row["sequence_no"]),
                item_id=str(row["item_id"]),
                selected_option_index=int(
                    row["selected_option_index"]
                ),
                correct=bool(row["correct"]),
                predicted_correct_probability=float(
                    row["predicted_correct_probability"]
                ),
                prior_mastery=_beliefs_from_json(
                    str(row["prior_mastery_json"])
                ),
                updated_mastery=_beliefs_from_json(
                    str(row["updated_mastery_json"])
                ),
                created_at=str(row["created_at"]),
            )
            for row in event_rows
        ]

        return DiagnosticSessionEventsResponse(
            session_id=session_id,
            events=events,
        )

    @router.get(
        "/diagnostic/sessions/{session_id}/calibration",
        response_model=DiagnosticSessionCalibrationResponse,
    )
    def session_calibration(
        session_id: str,
    ) -> DiagnosticSessionCalibrationResponse:
        with _open_db(resolved_db) as connection:
            session_row = connection.execute(
                """
                SELECT session_id
                FROM diagnostic_sessions
                WHERE session_id = ?
                """,
                (session_id,),
            ).fetchone()

            if session_row is None:
                raise HTTPException(
                    status_code=404,
                    detail="Diagnostic session not found.",
                )

            event_rows = connection.execute(
                """
                SELECT
                    predicted_correct_probability,
                    correct
                FROM diagnostic_session_events
                WHERE session_id = ?
                ORDER BY sequence_no
                """,
                (session_id,),
            ).fetchall()

        points = [
            CalibrationPoint(
                predicted_probability=float(
                    row["predicted_correct_probability"]
                ),
                outcome=bool(row["correct"]),
            )
            for row in event_rows
        ]

        return DiagnosticSessionCalibrationResponse(
            session_id=session_id,
            report=evaluate_calibration(points),
        )

    return router
