from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from typing import Any, Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

from ai_learning_twin_learning_engine.adaptive_practice import (
    PracticeState,
    select_next_learning_action,
)
from ai_learning_twin_learning_engine.adaptive_practice_evidence import (
    InMemoryPracticeEvidenceRepository,
    PracticeEvidence,
    PracticeEvidenceRepository,
    PracticePersistenceConflictError,
    PracticeSessionSnapshot,
    build_practice_append_command,
    new_practice_session,
)
from ai_learning_twin_learning_engine.practice_item_resolver import (
    PracticeActionType,
    PracticeItemResolution,
    PracticeItemResolver,
    create_default_practice_item_resolver,
)


PRACTICE_RUNTIME_VERSION = "m3-practice-runtime-0.2"
PRACTICE_RUNTIME_MODE = "development-only-synthetic"

SESSION_RE = re.compile(r"^ses_[A-Za-z0-9_-]{8,96}$")
LEARNER_RE = re.compile(r"^lrn_[A-Za-z0-9_-]{8,96}$")
EVENT_RE = re.compile(r"^evt_[A-Za-z0-9_-]{8,96}$")
IDEMPOTENCY_RE = re.compile(r"^[A-Za-z0-9_-]{12,160}$")

_DEFAULT_REPOSITORY = InMemoryPracticeEvidenceRepository()


def _require_pattern(
    value: str,
    *,
    pattern: re.Pattern[str],
    name: str,
) -> str:
    normalized = value.strip()
    if not pattern.fullmatch(normalized):
        raise ValueError(f"{name} has an invalid development pseudonym format")
    return normalized


class PracticeSessionCreateRequest(BaseModel):
    session_id: str
    learner_pseudonym: str
    create_idempotency_key: str
    target_skill_id: str = Field(min_length=1, max_length=160)
    mastery_probability: float = Field(ge=0.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0)
    prerequisite_gaps: list[str] = Field(default_factory=list, max_length=50)
    synthetic: Literal[True] = True

    @field_validator("session_id")
    @classmethod
    def validate_session_id(cls, value: str) -> str:
        return _require_pattern(
            value,
            pattern=SESSION_RE,
            name="session_id",
        )

    @field_validator("learner_pseudonym")
    @classmethod
    def validate_learner_pseudonym(cls, value: str) -> str:
        return _require_pattern(
            value,
            pattern=LEARNER_RE,
            name="learner_pseudonym",
        )

    @field_validator("create_idempotency_key")
    @classmethod
    def validate_create_key(cls, value: str) -> str:
        return _require_pattern(
            value,
            pattern=IDEMPOTENCY_RE,
            name="create_idempotency_key",
        )


class PracticeEvidenceRequest(BaseModel):
    expected_version: int = Field(ge=0)
    event_id: str
    idempotency_key: str
    practice_item_id: str = Field(min_length=1, max_length=200)
    correct: bool
    mastery_probability: float = Field(ge=0.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0)
    misconception_ids: list[str] = Field(default_factory=list, max_length=50)
    synthetic: Literal[True] = True

    @field_validator("event_id")
    @classmethod
    def validate_event_id(cls, value: str) -> str:
        return _require_pattern(
            value,
            pattern=EVENT_RE,
            name="event_id",
        )

    @field_validator("idempotency_key")
    @classmethod
    def validate_event_key(cls, value: str) -> str:
        return _require_pattern(
            value,
            pattern=IDEMPOTENCY_RE,
            name="idempotency_key",
        )


class PracticeItemResolveRequest(BaseModel):
    action_type: PracticeActionType
    target_skill_id: str = Field(min_length=1, max_length=160)
    current_practice_item_id: str | None = Field(
        default=None,
        max_length=200,
    )
    synthetic: Literal[True] = True


class PracticeSessionResponse(BaseModel):
    runtime_version: str
    runtime_mode: str
    persistence_backend: str
    session_id: str
    learner_pseudonym: str
    version: int
    status: str
    session_target_skill_id: str
    mastery_probability: float
    confidence: float
    prerequisite_gaps: list[str]
    active_misconception_ids: list[str]
    consecutive_incorrect: int
    consecutive_correct: int
    successful_retrievals: int
    next_review_due_at: datetime | None
    action_type: str
    action_target_skill_id: str
    reason_code: str
    policy_version: str
    production_eligible: Literal[False] = False
    high_stakes_eligible: Literal[False] = False
    eligibility_reason: str = "teacher_review_pending_development_only"


class PracticeEventListResponse(BaseModel):
    runtime_version: str
    session_id: str
    count: int
    events: list[dict[str, Any]]


def _current_action(
    snapshot: PracticeSessionSnapshot,
    *,
    now: datetime,
):
    state = PracticeState(
        target_skill_id=snapshot.target_skill_id,
        mastery_probability=snapshot.mastery_probability,
        confidence=snapshot.confidence,
        prerequisite_gaps=snapshot.prerequisite_gaps,
        active_misconception_ids=snapshot.active_misconception_ids,
        consecutive_incorrect=snapshot.consecutive_incorrect,
        consecutive_correct=snapshot.consecutive_correct,
        successful_retrievals=snapshot.successful_retrievals,
        next_review_due_at=snapshot.next_review_due_at,
    )
    return select_next_learning_action(state, now=now)


def _action_target_from_event(
    snapshot_before: PracticeSessionSnapshot,
    action_type: str,
) -> str:
    if (
        action_type == "PREREQUISITE_REMEDIATION"
        and snapshot_before.prerequisite_gaps
    ):
        return sorted(
            {
                value.strip()
                for value in snapshot_before.prerequisite_gaps
                if value.strip()
            }
        )[0]

    return snapshot_before.target_skill_id


def _response(
    snapshot: PracticeSessionSnapshot,
    *,
    action_type: str,
    action_target_skill_id: str,
    reason_code: str,
    persistence_backend: str,
) -> PracticeSessionResponse:
    return PracticeSessionResponse(
        runtime_version=PRACTICE_RUNTIME_VERSION,
        runtime_mode=PRACTICE_RUNTIME_MODE,
        persistence_backend=persistence_backend,
        session_id=snapshot.session_id,
        learner_pseudonym=snapshot.learner_pseudonym,
        version=snapshot.version,
        status=snapshot.status,
        session_target_skill_id=snapshot.target_skill_id,
        mastery_probability=snapshot.mastery_probability,
        confidence=snapshot.confidence,
        prerequisite_gaps=list(snapshot.prerequisite_gaps),
        active_misconception_ids=list(
            snapshot.active_misconception_ids
        ),
        consecutive_incorrect=snapshot.consecutive_incorrect,
        consecutive_correct=snapshot.consecutive_correct,
        successful_retrievals=snapshot.successful_retrievals,
        next_review_due_at=snapshot.next_review_due_at,
        action_type=action_type,
        action_target_skill_id=action_target_skill_id,
        reason_code=reason_code,
        policy_version=snapshot.policy_version,
        production_eligible=False,
        high_stakes_eligible=False,
        eligibility_reason="teacher_review_pending_development_only",
    )


def create_adaptive_practice_runtime_router(
    repository: PracticeEvidenceRepository | None = None,
    *,
    item_resolver: PracticeItemResolver | None = None,
    persistence_backend: str = "memory",
) -> APIRouter:
    repo = repository or _DEFAULT_REPOSITORY
    resolver = item_resolver or create_default_practice_item_resolver()
    router = APIRouter(
        prefix="/v1/adaptive-practice",
        tags=["adaptive-practice-runtime"],
    )

    @router.post(
        "/resolve-item",
        response_model=PracticeItemResolution,
    )
    def resolve_item(
        request: PracticeItemResolveRequest,
    ) -> PracticeItemResolution:
        try:
            return resolver.resolve(
                action_type=request.action_type,
                target_skill_id=request.target_skill_id,
                current_practice_item_id=request.current_practice_item_id,
            )
        except LookupError as exc:
            raise HTTPException(
                status_code=404,
                detail=str(exc),
            ) from exc
        except ValueError as exc:
            raise HTTPException(
                status_code=422,
                detail=str(exc),
            ) from exc

    @router.post(
        "/sessions",
        response_model=PracticeSessionResponse,
    )
    def create_session(
        request: PracticeSessionCreateRequest,
    ) -> PracticeSessionResponse:
        now = datetime.now(UTC)

        snapshot = new_practice_session(
            session_id=request.session_id,
            learner_pseudonym=request.learner_pseudonym,
            target_skill_id=request.target_skill_id.strip(),
            mastery_probability=request.mastery_probability,
            confidence=request.confidence,
            prerequisite_gaps=tuple(request.prerequisite_gaps),
            now=now,
        )

        try:
            persisted = repo.create_session(
                snapshot,
                idempotency_key=request.create_idempotency_key,
            )
        except PracticePersistenceConflictError as exc:
            raise HTTPException(
                status_code=409,
                detail=str(exc),
            ) from exc
        except ValueError as exc:
            raise HTTPException(
                status_code=422,
                detail=str(exc),
            ) from exc

        action = _current_action(persisted, now=now)

        return _response(
            persisted,
            action_type=action.action_type,
            action_target_skill_id=action.target_skill_id,
            reason_code=action.reason_code,
            persistence_backend=persistence_backend,
        )

    @router.get(
        "/sessions/{session_id}",
        response_model=PracticeSessionResponse,
    )
    def get_session(session_id: str) -> PracticeSessionResponse:
        try:
            normalized = _require_pattern(
                session_id,
                pattern=SESSION_RE,
                name="session_id",
            )
        except ValueError as exc:
            raise HTTPException(
                status_code=422,
                detail=str(exc),
            ) from exc

        snapshot = repo.load_session(normalized)

        if snapshot is None:
            raise HTTPException(
                status_code=404,
                detail="practice session not found",
            )

        action = _current_action(
            snapshot,
            now=datetime.now(UTC),
        )

        return _response(
            snapshot,
            action_type=action.action_type,
            action_target_skill_id=action.target_skill_id,
            reason_code=action.reason_code,
            persistence_backend=persistence_backend,
        )

    @router.post(
        "/sessions/{session_id}/evidence",
        response_model=PracticeSessionResponse,
    )
    def append_evidence(
        session_id: str,
        request: PracticeEvidenceRequest,
    ) -> PracticeSessionResponse:
        try:
            normalized = _require_pattern(
                session_id,
                pattern=SESSION_RE,
                name="session_id",
            )
        except ValueError as exc:
            raise HTTPException(
                status_code=422,
                detail=str(exc),
            ) from exc

        current = repo.load_session(normalized)

        if current is None:
            raise HTTPException(
                status_code=404,
                detail="practice session not found",
            )

        stored_events = [
            json.loads(value)
            for value in repo.list_events(normalized)
        ]

        replay = next(
            (
                event
                for event in stored_events
                if event.get("idempotency_key")
                == request.idempotency_key
            ),
            None,
        )

        if replay is not None:
            expected_replay_version = int(replay["sequence_no"]) - 1

            replay_matches = (
                request.expected_version == expected_replay_version
                and replay.get("event_id") == request.event_id
                and replay.get("practice_item_id")
                == request.practice_item_id.strip()
                and bool(replay.get("correct")) is request.correct
                and float(replay.get("mastery_probability"))
                == request.mastery_probability
                and float(replay.get("confidence"))
                == request.confidence
                and list(replay.get("misconception_ids", []))
                == request.misconception_ids
                and replay.get("synthetic") is True
            )

            if not replay_matches:
                raise HTTPException(
                    status_code=409,
                    detail=(
                        "idempotency_key is bound to different "
                        "practice evidence"
                    ),
                )

            if current.version != int(replay["sequence_no"]):
                raise HTTPException(
                    status_code=409,
                    detail=(
                        "idempotent replay is superseded by a later "
                        "practice session version"
                    ),
                )

            action_type = str(replay["action_type"])

            return _response(
                current,
                action_type=action_type,
                action_target_skill_id=_action_target_from_event(
                    current,
                    action_type,
                ),
                reason_code=str(replay["reason_code"]),
                persistence_backend=persistence_backend,
            )

        if current.version != request.expected_version:
            raise HTTPException(
                status_code=409,
                detail=(
                    "stale expected_version for practice evidence append"
                ),
            )

        evidence = PracticeEvidence(
            event_id=request.event_id,
            idempotency_key=request.idempotency_key,
            practice_item_id=request.practice_item_id.strip(),
            correct=request.correct,
            mastery_probability=request.mastery_probability,
            confidence=request.confidence,
            misconception_ids=tuple(request.misconception_ids),
            occurred_at=datetime.now(UTC),
            synthetic=True,
            high_stakes_eligible=False,
        )

        try:
            command = build_practice_append_command(
                current,
                evidence,
            )
            event_payload = json.loads(command.event_json)
            persisted = repo.append_evidence_and_update_snapshot(
                command
            )
        except PracticePersistenceConflictError as exc:
            raise HTTPException(
                status_code=409,
                detail=str(exc),
            ) from exc
        except (KeyError, ValueError) as exc:
            raise HTTPException(
                status_code=422,
                detail=str(exc),
            ) from exc

        action_type = str(event_payload["action_type"])
        reason_code = str(event_payload["reason_code"])

        return _response(
            persisted,
            action_type=action_type,
            action_target_skill_id=_action_target_from_event(
                current,
                action_type,
            ),
            reason_code=reason_code,
            persistence_backend=persistence_backend,
        )

    @router.get(
        "/sessions/{session_id}/events",
        response_model=PracticeEventListResponse,
    )
    def list_events(
        session_id: str,
    ) -> PracticeEventListResponse:
        try:
            normalized = _require_pattern(
                session_id,
                pattern=SESSION_RE,
                name="session_id",
            )
        except ValueError as exc:
            raise HTTPException(
                status_code=422,
                detail=str(exc),
            ) from exc

        if repo.load_session(normalized) is None:
            raise HTTPException(
                status_code=404,
                detail="practice session not found",
            )

        events = [
            json.loads(value)
            for value in repo.list_events(normalized)
        ]

        return PracticeEventListResponse(
            runtime_version=PRACTICE_RUNTIME_VERSION,
            session_id=normalized,
            count=len(events),
            events=events,
        )

    return router
