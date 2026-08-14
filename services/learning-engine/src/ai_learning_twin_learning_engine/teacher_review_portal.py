from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Literal

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

REQUIRED_ROLE = "grade_8_mathematics_teacher"
SOURCE_SHA256 = "9614B7B431F5591333F2AF87E7D2878C7BB839588BFFBF8FFE0E65D39B04A758"
CHECKLIST_KEYS = (
    "source_alignment",
    "atomic_granularity",
    "prerequisite_logic",
    "mastery_evidence",
    "misconception_mapping",
    "diagnostic_clarity",
    "age_appropriate_language",
)


@dataclass(frozen=True)
class BatchSpec:
    key: str
    batch_id: str
    title_fa: str
    chapter_ids: tuple[str, ...]
    diagnostics_file: str
    expected_skill_count: int
    expected_diagnostic_count: int
    review_id_code: str


BATCH_SPECS: dict[str, BatchSpec] = {
    "ch01": BatchSpec(
        key="ch01",
        batch_id="CH01-BATCH-01",
        title_fa="فصل ۱ · عددهای صحیح و گویا",
        chapter_ids=("IR-MATH-G8-CH-01",),
        diagnostics_file="diagnostics-ch01.json",
        expected_skill_count=20,
        expected_diagnostic_count=20,
        review_id_code="CH01",
    ),
    "ch02-ch03": BatchSpec(
        key="ch02-ch03",
        batch_id="CH02-CH03-BATCH-02",
        title_fa="فصل‌های ۲ و ۳ · عددهای اول و چندضلعی‌ها",
        chapter_ids=("IR-MATH-G8-CH-02", "IR-MATH-G8-CH-03"),
        diagnostics_file="diagnostics-ch02-ch03.json",
        expected_skill_count=34,
        expected_diagnostic_count=34,
        review_id_code="CH02-CH03",
    ),
    "ch04-ch06": BatchSpec(
        key="ch04-ch06",
        batch_id="CH04-CH06-BATCH-03",
        title_fa="فصل‌های ۴ تا ۶ · جبر و معادله، بردار و مختصات، مثلث",
        chapter_ids=(
            "IR-MATH-G8-CH-04",
            "IR-MATH-G8-CH-05",
            "IR-MATH-G8-CH-06",
        ),
        diagnostics_file="diagnostics-ch04-ch06.json",
        expected_skill_count=44,
        expected_diagnostic_count=44,
        review_id_code="CH04-CH06",
    ),
}
BATCH_BY_ID = {spec.batch_id: spec for spec in BATCH_SPECS.values()}

# M1.5 compatibility constants.
BATCH_ID = BATCH_SPECS["ch01"].batch_id
CHAPTER_ID = BATCH_SPECS["ch01"].chapter_ids[0]


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat()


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
        raise RuntimeError(f"ALT_CURRICULUM_G8_DIR does not exist: {candidate}")

    current = Path(__file__).resolve()
    for parent in current.parents:
        candidate = parent / "data" / "curriculum" / "ir" / "math" / "g8"
        if (candidate / "skills.json").is_file():
            return candidate

    raise RuntimeError(
        "Could not locate Grade 8 curriculum data. "
        "Set ALT_CURRICULUM_G8_DIR when running outside the source checkout."
    )


def _resolve_db_path(explicit: Path | None = None) -> Path:
    if explicit is not None:
        return explicit.expanduser().resolve()

    configured = os.getenv("ALT_TEACHER_REVIEW_DB")
    if configured:
        return Path(configured).expanduser().resolve()

    shared_state = os.getenv("ALT_STATE_DB")
    if shared_state:
        return Path(shared_state).expanduser().resolve()

    return (
        Path.home()
        / ".ai-learning-twin"
        / "teacher-review-m1.5.sqlite3"
    ).resolve()


def _read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _record_sha256(record: dict[str, Any]) -> str:
    text = json.dumps(
        record,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(text.encode("utf-8")).hexdigest().upper()


def _reviewer_token(reviewer_id: str) -> str:
    return hashlib.sha256(reviewer_id.encode("utf-8")).hexdigest()[:8].upper()


def get_batch_spec(batch_key: str) -> BatchSpec:
    spec = BATCH_SPECS.get(batch_key)
    if spec is None:
        raise HTTPException(status_code=404, detail="Teacher review batch was not found.")
    return spec


def get_batch_spec_by_id(batch_id: str) -> BatchSpec:
    spec = BATCH_BY_ID.get(batch_id)
    if spec is None:
        raise ValueError(f"Unknown teacher review batch_id: {batch_id}")
    return spec


class QualificationEvidence(BaseModel):
    kind: Literal[
        "school_employment",
        "teaching_credential",
        "institutional_attestation",
        "other_verifiable",
    ]
    reference: str = Field(min_length=3, max_length=240)


class SessionRequest(BaseModel):
    access_code: str = Field(min_length=1, max_length=512)
    reviewer_id: str = Field(min_length=3, max_length=120)
    reviewer_name: str = Field(min_length=2, max_length=160)
    qualification_evidence: QualificationEvidence


class ReviewerProfile(BaseModel):
    reviewer_id: str
    reviewer_name: str
    reviewer_role: Literal["grade_8_mathematics_teacher"]
    qualification_evidence: QualificationEvidence


class SessionResponse(BaseModel):
    session_token: str
    expires_at: str
    reviewer: ReviewerProfile


class ReviewChecklist(BaseModel):
    source_alignment: bool | None = None
    atomic_granularity: bool | None = None
    prerequisite_logic: bool | None = None
    mastery_evidence: bool | None = None
    misconception_mapping: bool | None = None
    diagnostic_clarity: bool | None = None
    age_appropriate_language: bool | None = None


class ReviewDecision(BaseModel):
    id: str = Field(min_length=3)
    decision: Literal["accept", "revise", "reject"] | None = None
    rationale: str = Field(default="", max_length=4000)
    checklist: ReviewChecklist = Field(default_factory=ReviewChecklist)


class DraftRequest(BaseModel):
    skill_decisions: list[ReviewDecision]
    diagnostic_decisions: list[ReviewDecision]
    human_attestation: bool = False


class DraftResponse(BaseModel):
    batch_id: str
    reviewer_id: str
    updated_at: str | None
    draft: DraftRequest


class BatchSummary(BaseModel):
    key: str
    batch_id: str
    title_fa: str
    chapter_ids: list[str]
    skill_count: int
    diagnostic_count: int
    accepted_skill_count: int


class BatchResponse(BaseModel):
    key: str
    batch_id: str
    title_fa: str
    chapter_ids: list[str]
    required_reviewer_role: Literal["grade_8_mathematics_teacher"]
    source_artifact_sha256: str
    skills: list[dict[str, Any]]
    diagnostics: list[dict[str, Any]]
    accepted_skill_count: int


class SubmitResponse(BaseModel):
    submission_id: str
    review_id: str
    batch_id: str
    record_sha256: str
    submitted_at: str
    status: Literal["submitted_for_acceptance_lifecycle"]


class TeacherReviewStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path

    def _connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.db_path, timeout=5.0)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA journal_mode = WAL")
        self._ensure_schema(connection)
        return connection

    @staticmethod
    def _ensure_schema(connection: sqlite3.Connection) -> None:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS teacher_review_sessions (
                token_hash TEXT PRIMARY KEY,
                reviewer_id TEXT NOT NULL,
                reviewer_name TEXT NOT NULL,
                reviewer_role TEXT NOT NULL,
                evidence_kind TEXT NOT NULL,
                evidence_reference TEXT NOT NULL,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS teacher_review_drafts (
                reviewer_id TEXT NOT NULL,
                batch_id TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                PRIMARY KEY (reviewer_id, batch_id)
            );

            CREATE TABLE IF NOT EXISTS teacher_review_submissions (
                submission_id TEXT PRIMARY KEY,
                reviewer_id TEXT NOT NULL,
                batch_id TEXT NOT NULL,
                review_id TEXT NOT NULL UNIQUE,
                record_json TEXT NOT NULL,
                record_sha256 TEXT NOT NULL,
                submitted_at TEXT NOT NULL
            );
            """
        )

    def create_session(self, reviewer: ReviewerProfile) -> tuple[str, str]:
        token = secrets.token_urlsafe(32)
        now = _utc_now()
        expires = now + timedelta(hours=8)

        with self._connect() as connection:
            connection.execute(
                "DELETE FROM teacher_review_sessions WHERE expires_at <= ?",
                (_iso(now),),
            )
            connection.execute(
                """
                INSERT INTO teacher_review_sessions (
                    token_hash, reviewer_id, reviewer_name, reviewer_role,
                    evidence_kind, evidence_reference, created_at, expires_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    _token_hash(token),
                    reviewer.reviewer_id,
                    reviewer.reviewer_name,
                    reviewer.reviewer_role,
                    reviewer.qualification_evidence.kind,
                    reviewer.qualification_evidence.reference,
                    _iso(now),
                    _iso(expires),
                ),
            )

        return token, _iso(expires)

    def require_session(self, token: str) -> ReviewerProfile:
        now = _iso(_utc_now())

        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT reviewer_id, reviewer_name, reviewer_role,
                       evidence_kind, evidence_reference, expires_at
                FROM teacher_review_sessions
                WHERE token_hash = ?
                """,
                (_token_hash(token),),
            ).fetchone()

            if row is None:
                raise HTTPException(status_code=401, detail="Teacher session is invalid.")

            if row["expires_at"] <= now:
                connection.execute(
                    "DELETE FROM teacher_review_sessions WHERE token_hash = ?",
                    (_token_hash(token),),
                )
                raise HTTPException(status_code=401, detail="Teacher session has expired.")

        return ReviewerProfile(
            reviewer_id=row["reviewer_id"],
            reviewer_name=row["reviewer_name"],
            reviewer_role=row["reviewer_role"],
            qualification_evidence=QualificationEvidence(
                kind=row["evidence_kind"],
                reference=row["evidence_reference"],
            ),
        )

    def save_draft(
        self,
        reviewer_id: str,
        batch_id: str,
        draft: DraftRequest,
    ) -> str:
        updated_at = _iso(_utc_now())
        payload = json.dumps(
            draft.model_dump(mode="json"),
            ensure_ascii=False,
            separators=(",", ":"),
        )

        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO teacher_review_drafts (
                    reviewer_id, batch_id, payload_json, updated_at
                ) VALUES (?, ?, ?, ?)
                ON CONFLICT(reviewer_id, batch_id) DO UPDATE SET
                    payload_json = excluded.payload_json,
                    updated_at = excluded.updated_at
                """,
                (reviewer_id, batch_id, payload, updated_at),
            )

        return updated_at

    def load_draft(
        self,
        reviewer_id: str,
        batch_id: str,
    ) -> tuple[DraftRequest | None, str | None]:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT payload_json, updated_at
                FROM teacher_review_drafts
                WHERE reviewer_id = ? AND batch_id = ?
                """,
                (reviewer_id, batch_id),
            ).fetchone()

        if row is None:
            return None, None

        return (
            DraftRequest.model_validate_json(row["payload_json"]),
            row["updated_at"],
        )

    def save_submission(
        self,
        reviewer_id: str,
        batch_id: str,
        review_id: str,
        record: dict[str, Any],
    ) -> tuple[str, str, str]:
        submission_id = "TRS-" + secrets.token_hex(8).upper()
        submitted_at = _iso(_utc_now())
        record_sha256 = _record_sha256(record)
        record_json = json.dumps(
            record,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        )

        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO teacher_review_submissions (
                    submission_id, reviewer_id, batch_id, review_id,
                    record_json, record_sha256, submitted_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    submission_id,
                    reviewer_id,
                    batch_id,
                    review_id,
                    record_json,
                    record_sha256,
                    submitted_at,
                ),
            )

        return submission_id, record_sha256, submitted_at

    def load_submission(
        self,
        submission_id: str,
        reviewer_id: str,
    ) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT record_json
                FROM teacher_review_submissions
                WHERE submission_id = ? AND reviewer_id = ?
                """,
                (submission_id, reviewer_id),
            ).fetchone()

        return json.loads(row["record_json"]) if row is not None else None


def _bearer(authorization: str | None) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Teacher session is required.")

    token = authorization[7:].strip()
    if not token:
        raise HTTPException(status_code=401, detail="Teacher session is required.")

    return token


def load_review_batch(
    root: Path,
    batch_key: str,
) -> tuple[BatchSpec, list[dict[str, Any]], list[dict[str, Any]], int]:
    spec = get_batch_spec(batch_key)
    skills_doc = _read_json(root / "skills.json")
    diagnostics_doc = _read_json(root / spec.diagnostics_file)

    skills = [
        item
        for item in skills_doc["skills"]
        if item["chapter_id"] in set(spec.chapter_ids)
    ]
    diagnostics = list(diagnostics_doc["diagnostics"])

    if len(skills) != spec.expected_skill_count:
        raise RuntimeError(
            f"{spec.batch_id} requires exactly {spec.expected_skill_count} skills."
        )

    if len(diagnostics) != spec.expected_diagnostic_count:
        raise RuntimeError(
            f"{spec.batch_id} requires exactly {spec.expected_diagnostic_count} diagnostics."
        )

    skill_ids = {item["id"] for item in skills}
    for diagnostic in diagnostics:
        linked = set(diagnostic.get("skill_ids", []))
        if not linked or not linked.issubset(skill_ids):
            raise RuntimeError(
                f"Diagnostic {diagnostic['id']} is not contained in batch {spec.batch_id}."
            )

    accepted_in_batch = sum(
        1 for item in skills if item.get("review_status") == "accepted"
    )

    return spec, skills, diagnostics, accepted_in_batch


def _empty_draft(
    skills: list[dict[str, Any]],
    diagnostics: list[dict[str, Any]],
) -> DraftRequest:
    return DraftRequest(
        skill_decisions=[ReviewDecision(id=item["id"]) for item in skills],
        diagnostic_decisions=[
            ReviewDecision(id=item["id"]) for item in diagnostics
        ],
        human_attestation=False,
    )


def _index_complete(
    decisions: list[ReviewDecision],
    expected_ids: set[str],
    kind: str,
) -> dict[str, ReviewDecision]:
    ids = [item.id for item in decisions]

    if len(ids) != len(set(ids)):
        raise HTTPException(status_code=422, detail=f"Duplicate {kind} decision ID.")

    if set(ids) != expected_ids:
        raise HTTPException(
            status_code=422,
            detail=f"{kind.capitalize()} decisions must cover the full batch.",
        )

    return {item.id: item for item in decisions}


def _validate_submission(
    draft: DraftRequest,
    skills: list[dict[str, Any]],
    diagnostics: list[dict[str, Any]],
) -> None:
    if draft.human_attestation is not True:
        raise HTTPException(
            status_code=422,
            detail="Human attestation must be explicitly confirmed.",
        )

    skill_map = {item["id"]: item for item in skills}
    diagnostic_map = {item["id"]: item for item in diagnostics}

    skill_decisions = _index_complete(
        draft.skill_decisions,
        set(skill_map),
        "skill",
    )
    diagnostic_decisions = _index_complete(
        draft.diagnostic_decisions,
        set(diagnostic_map),
        "diagnostic",
    )

    for kind, decisions in (
        ("skill", skill_decisions),
        ("diagnostic", diagnostic_decisions),
    ):
        for item_id, item in decisions.items():
            if item.decision is None:
                raise HTTPException(
                    status_code=422,
                    detail=f"{kind.capitalize()} {item_id} has no decision.",
                )

            if len(item.rationale.strip()) < 8:
                raise HTTPException(
                    status_code=422,
                    detail=f"{kind.capitalize()} {item_id} needs a rationale.",
                )

            checklist = item.checklist.model_dump()

            if any(checklist[key] is None for key in CHECKLIST_KEYS):
                raise HTTPException(
                    status_code=422,
                    detail=f"{kind.capitalize()} {item_id} checklist is incomplete.",
                )

            if item.decision == "accept" and not all(
                checklist[key] is True for key in CHECKLIST_KEYS
            ):
                raise HTTPException(
                    status_code=422,
                    detail=f"Accepted {kind} {item_id} must pass every checklist item.",
                )

    accepted_skills = {
        item_id
        for item_id, item in skill_decisions.items()
        if item.decision == "accept"
    }

    accepted_diagnostics = {
        item_id
        for item_id, item in diagnostic_decisions.items()
        if item.decision == "accept"
    }

    # Enforce prerequisite closure inside this batch. Cross-batch prerequisites are
    # intentionally left to the M1.4 repository acceptance gate, which evaluates
    # the full accepted graph when records are applied in sequence.
    for skill_id in accepted_skills:
        for prerequisite_id in skill_map[skill_id]["prerequisite_ids"]:
            if prerequisite_id in skill_map and prerequisite_id not in accepted_skills:
                raise HTTPException(
                    status_code=422,
                    detail=(
                        f"Accepted skill {skill_id} requires accepted prerequisite "
                        f"{prerequisite_id}."
                    ),
                )

    for diagnostic_id in accepted_diagnostics:
        for skill_id in diagnostic_map[diagnostic_id]["skill_ids"]:
            if skill_id not in accepted_skills:
                raise HTTPException(
                    status_code=422,
                    detail=(
                        f"Accepted diagnostic {diagnostic_id} requires accepted "
                        f"linked skill {skill_id}."
                    ),
                )


def _make_record(
    reviewer: ReviewerProfile,
    draft: DraftRequest,
    spec: BatchSpec,
) -> tuple[str, dict[str, Any]]:
    now = _utc_now()
    nonce = secrets.token_hex(4).upper()
    review_id = (
        f"IR-MATH-G8-REVIEW-{spec.review_id_code}-"
        + now.strftime("%Y%m%dT%H%M%SZ")
        + "-"
        + _reviewer_token(reviewer.reviewer_id)
        + "-"
        + nonce
    )

    def normalized(items: list[ReviewDecision]) -> list[dict[str, Any]]:
        return [
            {
                "id": item.id,
                "decision": item.decision,
                "rationale": item.rationale.strip(),
                "checklist": {
                    key: bool(getattr(item.checklist, key))
                    for key in CHECKLIST_KEYS
                },
            }
            for item in items
        ]

    return review_id, {
        "schema_version": "1.0.0",
        "review_id": review_id,
        "review_origin": "human_teacher_review",
        "human_attestation": True,
        "reviewer": {
            "reviewer_id": reviewer.reviewer_id,
            "reviewer_name": reviewer.reviewer_name,
            "reviewer_role": reviewer.reviewer_role,
            "qualification_evidence": (
                reviewer.qualification_evidence.model_dump(mode="json")
            ),
        },
        "reviewed_at": _iso(now),
        "source_artifact_sha256": SOURCE_SHA256,
        "skill_decisions": normalized(draft.skill_decisions),
        "diagnostic_decisions": normalized(draft.diagnostic_decisions),
    }


def create_teacher_review_router(
    *,
    curriculum_root: Path | None = None,
    db_path: Path | None = None,
    access_code: str | None = None,
) -> APIRouter:
    root = _resolve_curriculum_root(curriculum_root)
    store = TeacherReviewStore(_resolve_db_path(db_path))

    router = APIRouter(
        prefix="/v1/teacher-review",
        tags=["teacher-review"],
    )

    def require_reviewer(authorization: str | None) -> ReviewerProfile:
        return store.require_session(_bearer(authorization))

    @router.post("/session", response_model=SessionResponse)
    def create_session(request: SessionRequest) -> SessionResponse:
        expected = access_code or os.getenv("ALT_TEACHER_REVIEW_ACCESS_CODE")

        if not expected:
            raise HTTPException(
                status_code=503,
                detail="Set ALT_TEACHER_REVIEW_ACCESS_CODE on the server.",
            )

        if not hmac.compare_digest(request.access_code, expected):
            raise HTTPException(status_code=401, detail="Teacher access code is invalid.")

        reviewer = ReviewerProfile(
            reviewer_id=request.reviewer_id.strip(),
            reviewer_name=request.reviewer_name.strip(),
            reviewer_role=REQUIRED_ROLE,
            qualification_evidence=request.qualification_evidence,
        )

        token, expires_at = store.create_session(reviewer)

        return SessionResponse(
            session_token=token,
            expires_at=expires_at,
            reviewer=reviewer,
        )

    @router.get("/session/me", response_model=ReviewerProfile)
    def session_me(
        authorization: str | None = Header(default=None),
    ) -> ReviewerProfile:
        return require_reviewer(authorization)

    @router.get("/batches", response_model=list[BatchSummary])
    def list_batches(
        authorization: str | None = Header(default=None),
    ) -> list[BatchSummary]:
        require_reviewer(authorization)
        output: list[BatchSummary] = []

        for spec in BATCH_SPECS.values():
            _, skills, diagnostics, accepted_count = load_review_batch(root, spec.key)
            output.append(
                BatchSummary(
                    key=spec.key,
                    batch_id=spec.batch_id,
                    title_fa=spec.title_fa,
                    chapter_ids=list(spec.chapter_ids),
                    skill_count=len(skills),
                    diagnostic_count=len(diagnostics),
                    accepted_skill_count=accepted_count,
                )
            )

        return output

    @router.get("/batches/{batch_key}", response_model=BatchResponse)
    def get_batch(
        batch_key: str,
        authorization: str | None = Header(default=None),
    ) -> BatchResponse:
        require_reviewer(authorization)
        spec, skills, diagnostics, accepted_count = load_review_batch(root, batch_key)

        return BatchResponse(
            key=spec.key,
            batch_id=spec.batch_id,
            title_fa=spec.title_fa,
            chapter_ids=list(spec.chapter_ids),
            required_reviewer_role=REQUIRED_ROLE,
            source_artifact_sha256=SOURCE_SHA256,
            skills=skills,
            diagnostics=diagnostics,
            accepted_skill_count=accepted_count,
        )

    @router.get("/drafts/{batch_key}", response_model=DraftResponse)
    def get_draft(
        batch_key: str,
        authorization: str | None = Header(default=None),
    ) -> DraftResponse:
        reviewer = require_reviewer(authorization)
        spec, skills, diagnostics, _ = load_review_batch(root, batch_key)
        saved, updated_at = store.load_draft(reviewer.reviewer_id, spec.batch_id)

        return DraftResponse(
            batch_id=spec.batch_id,
            reviewer_id=reviewer.reviewer_id,
            updated_at=updated_at,
            draft=saved or _empty_draft(skills, diagnostics),
        )

    @router.put("/drafts/{batch_key}", response_model=DraftResponse)
    def save_draft(
        batch_key: str,
        request: DraftRequest,
        authorization: str | None = Header(default=None),
    ) -> DraftResponse:
        reviewer = require_reviewer(authorization)
        spec, skills, diagnostics, _ = load_review_batch(root, batch_key)

        _index_complete(
            request.skill_decisions,
            {item["id"] for item in skills},
            "skill",
        )
        _index_complete(
            request.diagnostic_decisions,
            {item["id"] for item in diagnostics},
            "diagnostic",
        )

        updated_at = store.save_draft(
            reviewer.reviewer_id,
            spec.batch_id,
            request,
        )

        return DraftResponse(
            batch_id=spec.batch_id,
            reviewer_id=reviewer.reviewer_id,
            updated_at=updated_at,
            draft=request,
        )

    @router.post("/submit/{batch_key}", response_model=SubmitResponse)
    def submit_review(
        batch_key: str,
        request: DraftRequest,
        authorization: str | None = Header(default=None),
    ) -> SubmitResponse:
        reviewer = require_reviewer(authorization)
        spec, skills, diagnostics, _ = load_review_batch(root, batch_key)

        _validate_submission(request, skills, diagnostics)
        review_id, record = _make_record(reviewer, request, spec)
        submission_id, record_sha256, submitted_at = store.save_submission(
            reviewer.reviewer_id,
            spec.batch_id,
            review_id,
            record,
        )
        store.save_draft(reviewer.reviewer_id, spec.batch_id, request)

        return SubmitResponse(
            submission_id=submission_id,
            review_id=review_id,
            batch_id=spec.batch_id,
            record_sha256=record_sha256,
            submitted_at=submitted_at,
            status="submitted_for_acceptance_lifecycle",
        )

    @router.get("/submissions/{submission_id}/record")
    def get_submission_record(
        submission_id: str,
        authorization: str | None = Header(default=None),
    ) -> dict[str, Any]:
        reviewer = require_reviewer(authorization)
        record = store.load_submission(
            submission_id,
            reviewer.reviewer_id,
        )

        if record is None:
            raise HTTPException(status_code=404, detail="Submission was not found.")

        return record

    return router
