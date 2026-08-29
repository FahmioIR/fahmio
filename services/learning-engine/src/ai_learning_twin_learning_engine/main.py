from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from ai_learning_twin_learning_engine.runtime_cors import resolve_runtime_cors_origins
from ai_learning_twin_learning_engine.curriculum_runtime_gate import (
    create_curriculum_runtime_router,
)
from pydantic import BaseModel, Field

ALGORITHM_VERSION = "m1.2.1-runtime-baseline-0.2"
DEFAULT_PRIOR = 0.5
PREREQUISITE_READY_THRESHOLD = 0.60
MASTERED_THRESHOLD = 0.85
AT_RISK_THRESHOLD = 0.35


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _resolve_curriculum_root(explicit: Path | None = None) -> Path:
    if explicit is not None:
        candidate = explicit.expanduser().resolve()
        if candidate.is_dir():
            return candidate
        raise RuntimeError(f"Curriculum directory does not exist: {candidate}")

    configured = os.getenv("ALT_CURRICULUM_G8_DIR")
    if configured:
        candidate = Path(configured).expanduser().resolve()
        if candidate.is_dir():
            return candidate
        raise RuntimeError(
            f"ALT_CURRICULUM_G8_DIR does not exist: {candidate}"
        )

    current = Path(__file__).resolve()
    for parent in current.parents:
        candidate = parent / "data" / "curriculum" / "ir" / "math" / "g8"
        if (candidate / "skills.json").is_file():
            return candidate

    raise RuntimeError(
        "Could not locate data/curriculum/ir/math/g8. "
        "Set ALT_CURRICULUM_G8_DIR when running outside the source checkout."
    )


def _resolve_state_db(explicit: Path | None = None) -> Path:
    if explicit is not None:
        return explicit.expanduser().resolve()

    configured = os.getenv("ALT_STATE_DB")
    if configured:
        return Path(configured).expanduser().resolve()

    return (
        Path.home()
        / ".ai-learning-twin"
        / "student-state-m1.2.1.sqlite3"
    ).resolve()


class CurriculumRepository:
    def __init__(self, root: Path) -> None:
        self.root = root
        skills_payload = self._read_json("skills.json")
        misconceptions_payload = self._read_json("misconceptions.json")

        diagnostics: list[dict[str, Any]] = []
        for name in (
            "diagnostics-ch01.json",
            "diagnostics-ch02-ch03.json",
            "diagnostics-ch04-ch06.json",
        ):
            payload = self._read_json(name)
            diagnostics.extend(payload["diagnostics"])

        self.skills: list[dict[str, Any]] = skills_payload["skills"]
        self.skill_by_id = {skill["id"]: skill for skill in self.skills}
        self.diagnostics = diagnostics
        self.diagnostic_by_id = {
            diagnostic["id"]: diagnostic for diagnostic in diagnostics
        }
        self.diagnostic_by_skill: dict[str, dict[str, Any]] = {}

        for diagnostic in diagnostics:
            for skill_id in diagnostic["skill_ids"]:
                self.diagnostic_by_skill.setdefault(skill_id, diagnostic)

        self.misconception_by_id = {
            item["id"]: item
            for item in misconceptions_payload["misconceptions"]
        }

        declared = int(skills_payload["source_aligned_skill_count"])
        if declared != len(self.skills):
            raise RuntimeError(
                "Curriculum skill count mismatch: "
                f"declared={declared}, loaded={len(self.skills)}"
            )

        missing_diagnostics = [
            skill["id"]
            for skill in self.skills
            if skill["id"] not in self.diagnostic_by_skill
        ]
        if missing_diagnostics:
            raise RuntimeError(
                "Missing diagnostics for skills: "
                + ", ".join(missing_diagnostics[:10])
            )

    def _read_json(self, name: str) -> dict[str, Any]:
        path = self.root / name
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)


class SQLiteStateStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path

    def _connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.db_path, timeout=5.0)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA journal_mode = WAL")
        self._ensure_schema(connection)
        return connection

    @staticmethod
    def _ensure_schema(connection: sqlite3.Connection) -> None:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS student_mastery (
                student_id TEXT NOT NULL,
                skill_id TEXT NOT NULL,
                probability REAL NOT NULL,
                confidence REAL NOT NULL,
                label TEXT NOT NULL,
                attempt_count INTEGER NOT NULL,
                updated_at TEXT NOT NULL,
                PRIMARY KEY (student_id, skill_id)
            );

            CREATE TABLE IF NOT EXISTS attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                skill_id TEXT NOT NULL,
                diagnostic_id TEXT,
                selected_option_index INTEGER,
                correct INTEGER NOT NULL,
                prior_probability REAL NOT NULL,
                probability REAL NOT NULL,
                confidence REAL NOT NULL,
                label TEXT NOT NULL,
                algorithm_version TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_attempts_student_created
            ON attempts(student_id, id DESC);
            """
        )

    def get_mastery(
        self,
        student_id: str,
        skill_id: str,
    ) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT student_id, skill_id, probability, confidence,
                       label, attempt_count, updated_at
                FROM student_mastery
                WHERE student_id = ? AND skill_id = ?
                """,
                (student_id, skill_id),
            ).fetchone()

        return dict(row) if row is not None else None

    def mastery_map(self, student_id: str) -> dict[str, dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT student_id, skill_id, probability, confidence,
                       label, attempt_count, updated_at
                FROM student_mastery
                WHERE student_id = ?
                ORDER BY updated_at, skill_id
                """,
                (student_id,),
            ).fetchall()

        return {row["skill_id"]: dict(row) for row in rows}

    def upsert_mastery(
        self,
        *,
        student_id: str,
        skill_id: str,
        probability: float,
        confidence: float,
        label: str,
        attempt_count: int,
    ) -> dict[str, Any]:
        updated_at = _utc_now()

        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO student_mastery (
                    student_id, skill_id, probability, confidence,
                    label, attempt_count, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(student_id, skill_id) DO UPDATE SET
                    probability = excluded.probability,
                    confidence = excluded.confidence,
                    label = excluded.label,
                    attempt_count = excluded.attempt_count,
                    updated_at = excluded.updated_at
                """,
                (
                    student_id,
                    skill_id,
                    probability,
                    confidence,
                    label,
                    attempt_count,
                    updated_at,
                ),
            )

        return {
            "student_id": student_id,
            "skill_id": skill_id,
            "probability": probability,
            "confidence": confidence,
            "label": label,
            "attempt_count": attempt_count,
            "updated_at": updated_at,
        }

    def record_attempt(
        self,
        *,
        student_id: str,
        skill_id: str,
        diagnostic_id: str | None,
        selected_option_index: int | None,
        correct: bool,
        prior_probability: float,
        probability: float,
        confidence: float,
        label: str,
    ) -> dict[str, Any]:
        created_at = _utc_now()

        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO attempts (
                    student_id, skill_id, diagnostic_id,
                    selected_option_index, correct, prior_probability,
                    probability, confidence, label, algorithm_version,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    student_id,
                    skill_id,
                    diagnostic_id,
                    selected_option_index,
                    int(correct),
                    prior_probability,
                    probability,
                    confidence,
                    label,
                    ALGORITHM_VERSION,
                    created_at,
                ),
            )
            attempt_id = int(cursor.lastrowid)

        return {
            "id": attempt_id,
            "student_id": student_id,
            "skill_id": skill_id,
            "diagnostic_id": diagnostic_id,
            "selected_option_index": selected_option_index,
            "correct": correct,
            "prior_probability": prior_probability,
            "probability": probability,
            "confidence": confidence,
            "label": label,
            "algorithm_version": ALGORITHM_VERSION,
            "created_at": created_at,
        }

    def attempts(self, student_id: str, limit: int = 100) -> list[dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, student_id, skill_id, diagnostic_id,
                       selected_option_index, correct, prior_probability,
                       probability, confidence, label, algorithm_version,
                       created_at
                FROM attempts
                WHERE student_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (student_id, limit),
            ).fetchall()

        payload: list[dict[str, Any]] = []
        for row in rows:
            item = dict(row)
            item["correct"] = bool(item["correct"])
            payload.append(item)
        return payload

    def attempt_count(self, student_id: str) -> int:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT COUNT(*) AS count FROM attempts WHERE student_id = ?",
                (student_id,),
            ).fetchone()

        return int(row["count"])

    def reset_student(self, student_id: str) -> None:
        with self._connect() as connection:
            connection.execute(
                "DELETE FROM attempts WHERE student_id = ?",
                (student_id,),
            )
            connection.execute(
                "DELETE FROM student_mastery WHERE student_id = ?",
                (student_id,),
            )


class HealthResponse(BaseModel):
    status: Literal["ok"]


class SkillSummary(BaseModel):
    id: str
    chapter_id: str
    title_fa: str
    prerequisite_ids: list[str]
    difficulty_band: int
    review_status: str


class SkillDetail(SkillSummary):
    description_fa: str
    mastery_evidence: list[str]
    misconception_ids: list[str]
    source_alignment: dict[str, str]


class SkillListResponse(BaseModel):
    count: int
    total_source_aligned_skills: int
    skills: list[SkillSummary]


class DiagnosticPublic(BaseModel):
    id: str
    skill_ids: list[str]
    prompt_fa: str
    options_fa: list[str]
    misconception_ids: list[str]
    authorship: str
    review_status: str


class MisconceptionSummary(BaseModel):
    id: str
    title_fa: str
    observable_pattern_fa: str


class MasteryRequest(BaseModel):
    student_id: str = Field(min_length=1)
    skill_id: str = Field(min_length=1)
    correct: bool
    prior_probability: float | None = Field(default=None, ge=0.0, le=1.0)


class MasteryResponse(BaseModel):
    student_id: str
    skill_id: str
    previous_probability: float
    probability: float
    confidence: float
    label: Literal["NOT_STARTED", "LEARNING", "AT_RISK", "MASTERED"]
    attempt_count: int
    algorithm_version: str


class DiagnosticAttemptRequest(BaseModel):
    student_id: str = Field(min_length=1)
    diagnostic_id: str = Field(min_length=1)
    selected_option_index: int = Field(ge=0)


class AttemptRecord(BaseModel):
    id: int
    student_id: str
    skill_id: str
    diagnostic_id: str | None
    selected_option_index: int | None
    correct: bool
    prior_probability: float
    probability: float
    confidence: float
    label: str
    algorithm_version: str
    created_at: str


class DiagnosticAttemptResponse(BaseModel):
    correct: bool
    correct_option_index: int
    mastery: MasteryResponse
    misconceptions: list[MisconceptionSummary]
    next_skill: SkillSummary | None


class StudentMasteryRecord(BaseModel):
    student_id: str
    skill_id: str
    probability: float
    confidence: float
    label: str
    attempt_count: int
    updated_at: str


class StudentStateResponse(BaseModel):
    student_id: str
    attempt_count: int
    mastery_records: list[StudentMasteryRecord]
    next_skill: SkillSummary | None


class AttemptHistoryResponse(BaseModel):
    student_id: str
    count: int
    attempts: list[AttemptRecord]


class ResetResponse(BaseModel):
    student_id: str
    status: Literal["reset"]


def baseline_update(
    prior: float,
    correct: bool,
    observation_count: int,
) -> tuple[float, float, str]:
    """
    Deterministic runtime baseline for the M1.2.1 vertical slice.

    This remains intentionally simple and auditable. M2 replaces it with a
    calibrated mastery estimator. Confidence here means only "more observations
    exist"; it is not a psychometric confidence interval.
    """
    delta = 0.12 if correct else -0.16
    probability = max(0.0, min(1.0, prior + delta))
    confidence = min(0.60, 0.25 + (0.05 * observation_count))

    if probability >= MASTERED_THRESHOLD:
        label = "MASTERED"
    elif probability < AT_RISK_THRESHOLD:
        label = "AT_RISK"
    else:
        label = "LEARNING"

    return probability, confidence, label


def _skill_summary(skill: dict[str, Any]) -> SkillSummary:
    return SkillSummary(
        id=skill["id"],
        chapter_id=skill["chapter_id"],
        title_fa=skill["title_fa"],
        prerequisite_ids=list(skill["prerequisite_ids"]),
        difficulty_band=int(skill["difficulty_band"]),
        review_status=skill["review_status"],
    )


def _skill_detail(skill: dict[str, Any]) -> SkillDetail:
    return SkillDetail(
        **_skill_summary(skill).model_dump(),
        description_fa=skill["description_fa"],
        mastery_evidence=list(skill["mastery_evidence"]),
        misconception_ids=list(skill["misconception_ids"]),
        source_alignment=dict(skill["source_alignment"]),
    )


def _diagnostic_public(diagnostic: dict[str, Any]) -> DiagnosticPublic:
    return DiagnosticPublic(
        id=diagnostic["id"],
        skill_ids=list(diagnostic["skill_ids"]),
        prompt_fa=diagnostic["prompt_fa"],
        options_fa=list(diagnostic["options_fa"]),
        misconception_ids=list(diagnostic["misconception_ids"]),
        authorship=diagnostic["authorship"],
        review_status=diagnostic["review_status"],
    )


def create_app(
    *,
    state_db_path: Path | None = None,
    curriculum_root: Path | None = None,
) -> FastAPI:
    curriculum = CurriculumRepository(
        _resolve_curriculum_root(curriculum_root)
    )
    store = SQLiteStateStore(_resolve_state_db(state_db_path))

    app = FastAPI(
        title="Fahmio — Learning Engine",
        version="0.2.0-m1.2.1",
        description=(
            "Runtime vertical slice over the source-aligned Grade 8 Math "
            "skill graph. Teacher review remains pending."
        ),
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=resolve_runtime_cors_origins(),
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )

    app.include_router(create_curriculum_runtime_router())

    def require_skill(skill_id: str) -> dict[str, Any]:
        skill = curriculum.skill_by_id.get(skill_id)
        if skill is None:
            raise HTTPException(
                status_code=404,
                detail=f"Unknown skill_id: {skill_id}",
            )
        return skill

    def require_diagnostic(diagnostic_id: str) -> dict[str, Any]:
        diagnostic = curriculum.diagnostic_by_id.get(diagnostic_id)
        if diagnostic is None:
            raise HTTPException(
                status_code=404,
                detail=f"Unknown diagnostic_id: {diagnostic_id}",
            )
        return diagnostic

    def next_skill_for(student_id: str) -> SkillSummary | None:
        mastery = store.mastery_map(student_id)

        for skill in curriculum.skills:
            state = mastery.get(skill["id"])
            if state is not None and state["probability"] < AT_RISK_THRESHOLD:
                return _skill_summary(skill)

        for skill in curriculum.skills:
            if skill["id"] in mastery:
                continue

            prerequisites_ready = all(
                prerequisite_id in mastery
                and mastery[prerequisite_id]["probability"]
                >= PREREQUISITE_READY_THRESHOLD
                for prerequisite_id in skill["prerequisite_ids"]
            )

            if prerequisites_ready:
                return _skill_summary(skill)

        for skill in curriculum.skills:
            state = mastery.get(skill["id"])
            if state is not None and state["probability"] < MASTERED_THRESHOLD:
                return _skill_summary(skill)

        return None

    def update_mastery(
        *,
        student_id: str,
        skill_id: str,
        correct: bool,
        requested_prior: float | None,
        diagnostic_id: str | None,
        selected_option_index: int | None,
    ) -> MasteryResponse:
        require_skill(skill_id)
        existing = store.get_mastery(student_id, skill_id)

        if existing is not None:
            prior = float(existing["probability"])
            previous_attempt_count = int(existing["attempt_count"])
        else:
            prior = (
                float(requested_prior)
                if requested_prior is not None
                else DEFAULT_PRIOR
            )
            previous_attempt_count = 0

        attempt_count = previous_attempt_count + 1
        probability, confidence, label = baseline_update(
            prior,
            correct,
            attempt_count,
        )

        store.upsert_mastery(
            student_id=student_id,
            skill_id=skill_id,
            probability=probability,
            confidence=confidence,
            label=label,
            attempt_count=attempt_count,
        )
        store.record_attempt(
            student_id=student_id,
            skill_id=skill_id,
            diagnostic_id=diagnostic_id,
            selected_option_index=selected_option_index,
            correct=correct,
            prior_probability=prior,
            probability=probability,
            confidence=confidence,
            label=label,
        )

        return MasteryResponse(
            student_id=student_id,
            skill_id=skill_id,
            previous_probability=prior,
            probability=probability,
            confidence=confidence,
            label=label,
            attempt_count=attempt_count,
            algorithm_version=ALGORITHM_VERSION,
        )

    @app.get("/healthz", response_model=HealthResponse)
    def healthz() -> HealthResponse:
        return HealthResponse(status="ok")

    @app.get("/v1/skills", response_model=SkillListResponse)
    def list_skills(
        chapter_id: str | None = None,
        limit: int = Query(default=100, ge=1, le=200),
    ) -> SkillListResponse:
        selected = [
            skill
            for skill in curriculum.skills
            if chapter_id is None or skill["chapter_id"] == chapter_id
        ][:limit]

        return SkillListResponse(
            count=len(selected),
            total_source_aligned_skills=len(curriculum.skills),
            skills=[_skill_summary(skill) for skill in selected],
        )

    @app.get("/v1/skills/{skill_id}", response_model=SkillDetail)
    def get_skill(skill_id: str) -> SkillDetail:
        return _skill_detail(require_skill(skill_id))

    @app.get(
        "/v1/skills/{skill_id}/diagnostic",
        response_model=DiagnosticPublic,
    )
    def get_skill_diagnostic(skill_id: str) -> DiagnosticPublic:
        require_skill(skill_id)
        diagnostic = curriculum.diagnostic_by_skill.get(skill_id)
        if diagnostic is None:
            raise HTTPException(
                status_code=404,
                detail=f"No diagnostic for skill_id: {skill_id}",
            )
        return _diagnostic_public(diagnostic)

    @app.post(
        "/v1/mastery/estimate",
        response_model=MasteryResponse,
    )
    def estimate_mastery(request: MasteryRequest) -> MasteryResponse:
        return update_mastery(
            student_id=request.student_id,
            skill_id=request.skill_id,
            correct=request.correct,
            requested_prior=request.prior_probability,
            diagnostic_id=None,
            selected_option_index=None,
        )

    @app.post(
        "/v1/diagnostics/attempt",
        response_model=DiagnosticAttemptResponse,
    )
    def submit_diagnostic_attempt(
        request: DiagnosticAttemptRequest,
    ) -> DiagnosticAttemptResponse:
        diagnostic = require_diagnostic(request.diagnostic_id)

        if request.selected_option_index >= len(diagnostic["options_fa"]):
            raise HTTPException(
                status_code=422,
                detail=(
                    "selected_option_index is outside the diagnostic "
                    "option range"
                ),
            )

        skill_id = diagnostic["skill_ids"][0]
        correct_index = int(diagnostic["correct_option_index"])
        correct = request.selected_option_index == correct_index

        mastery = update_mastery(
            student_id=request.student_id,
            skill_id=skill_id,
            correct=correct,
            requested_prior=None,
            diagnostic_id=diagnostic["id"],
            selected_option_index=request.selected_option_index,
        )

        misconceptions = []
        if not correct:
            for misconception_id in diagnostic["misconception_ids"]:
                misconception = curriculum.misconception_by_id.get(
                    misconception_id
                )
                if misconception is not None:
                    misconceptions.append(
                        MisconceptionSummary(
                            id=misconception["id"],
                            title_fa=misconception["title_fa"],
                            observable_pattern_fa=misconception[
                                "observable_pattern_fa"
                            ],
                        )
                    )

        return DiagnosticAttemptResponse(
            correct=correct,
            correct_option_index=correct_index,
            mastery=mastery,
            misconceptions=misconceptions,
            next_skill=next_skill_for(request.student_id),
        )

    @app.get(
        "/v1/students/{student_id}/state",
        response_model=StudentStateResponse,
    )
    def get_student_state(student_id: str) -> StudentStateResponse:
        mastery = store.mastery_map(student_id)

        ordered_records = [
            StudentMasteryRecord(**mastery[skill["id"]])
            for skill in curriculum.skills
            if skill["id"] in mastery
        ]

        return StudentStateResponse(
            student_id=student_id,
            attempt_count=store.attempt_count(student_id),
            mastery_records=ordered_records,
            next_skill=next_skill_for(student_id),
        )

    @app.get(
        "/v1/students/{student_id}/attempts",
        response_model=AttemptHistoryResponse,
    )
    def get_student_attempts(
        student_id: str,
        limit: int = Query(default=100, ge=1, le=500),
    ) -> AttemptHistoryResponse:
        attempts = [
            AttemptRecord(**item)
            for item in store.attempts(student_id, limit=limit)
        ]
        return AttemptHistoryResponse(
            student_id=student_id,
            count=len(attempts),
            attempts=attempts,
        )

    @app.get(
        "/v1/students/{student_id}/next-skill",
        response_model=SkillSummary | None,
    )
    def get_next_skill(student_id: str) -> SkillSummary | None:
        return next_skill_for(student_id)

    @app.delete(
        "/v1/students/{student_id}/state",
        response_model=ResetResponse,
    )
    def reset_student_state(student_id: str) -> ResetResponse:
        store.reset_student(student_id)
        return ResetResponse(student_id=student_id, status="reset")

    return app


app = create_app()
from ai_learning_twin_learning_engine.teacher_review_portal import (
    create_teacher_review_router,
)

app.include_router(create_teacher_review_router())
from ai_learning_twin_learning_engine.diagnostic_engine import (
    create_diagnostic_engine_router,
)

app.include_router(create_diagnostic_engine_router())
from ai_learning_twin_learning_engine.diagnostic_sessions import (
    create_diagnostic_session_router,
)

app.include_router(create_diagnostic_session_router())
from ai_learning_twin_learning_engine.adaptive_practice import (
    create_adaptive_practice_router,
)

app.include_router(create_adaptive_practice_router())
from ai_learning_twin_learning_engine.adaptive_practice_runtime import (
    create_adaptive_practice_runtime_router,
)

from ai_learning_twin_learning_engine.practice_runtime_binding import (
    create_practice_runtime_binding,
)

_m35_practice_binding = create_practice_runtime_binding()

app.include_router(
    create_adaptive_practice_runtime_router(
        repository=_m35_practice_binding.repository,
        persistence_backend=_m35_practice_binding.backend,
    )
)

from ai_learning_twin_learning_engine.socratic_tutor import (
    create_socratic_tutor_router,
)

from ai_learning_twin_learning_engine.socratic_tutor_runtime_gate import (
    create_socratic_tutor_runtime_router,
)
app.include_router(create_socratic_tutor_router())
app.include_router(create_socratic_tutor_runtime_router())
# M5.1 authenticated Teacher Intelligence API boundary.
from .teacher_intelligence_api import (
    configure_teacher_intelligence_persistence,
    router as teacher_intelligence_api_router,
)

configure_teacher_intelligence_persistence(_m35_practice_binding.repository)

app.include_router(teacher_intelligence_api_router)
