from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field


POLICY_VERSION = "m3-adaptive-practice-rule-v0.1"
DEFAULT_REVIEW_INTERVAL_DAYS = (1, 3, 7, 14, 30)

ActionType = Literal[
    "PREREQUISITE_REMEDIATION",
    "HINT",
    "SPACED_REVIEW",
    "HARDER_ITEM",
    "PARALLEL_ITEM",
]


@dataclass(frozen=True)
class PracticeState:
    target_skill_id: str
    mastery_probability: float
    confidence: float
    prerequisite_gaps: tuple[str, ...] = ()
    active_misconception_ids: tuple[str, ...] = ()
    consecutive_incorrect: int = 0
    consecutive_correct: int = 0
    successful_retrievals: int = 0
    next_review_due_at: datetime | None = None


@dataclass(frozen=True)
class LearningAction:
    action_type: ActionType
    target_skill_id: str
    reason_code: str
    policy_version: str = POLICY_VERSION
    production_eligible: bool = False
    eligibility_reason: str = "teacher_review_pending_development_only"


class NextActionRequest(BaseModel):
    target_skill_id: str = Field(min_length=1, max_length=160)
    mastery_probability: float = Field(ge=0.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0)
    prerequisite_gaps: list[str] = Field(default_factory=list, max_length=50)
    active_misconception_ids: list[str] = Field(default_factory=list, max_length=50)
    consecutive_incorrect: int = Field(default=0, ge=0, le=1000)
    consecutive_correct: int = Field(default=0, ge=0, le=1000)
    successful_retrievals: int = Field(default=0, ge=0, le=1000)
    next_review_due_at: datetime | None = None


class NextActionResponse(BaseModel):
    action_type: ActionType
    target_skill_id: str
    reason_code: str
    policy_version: str
    production_eligible: bool
    eligibility_reason: str
    recommended_review_at: datetime


def _require_aware(value: datetime, *, name: str) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{name} must be timezone-aware")
    return value.astimezone(UTC)


def next_spaced_review_at(
    reference_time: datetime,
    *,
    successful_retrievals: int,
    intervals_days: tuple[int, ...] = DEFAULT_REVIEW_INTERVAL_DAYS,
) -> datetime:
    reference_utc = _require_aware(reference_time, name="reference_time")

    if successful_retrievals < 0:
        raise ValueError("successful_retrievals must be >= 0")
    if not intervals_days or any(day <= 0 for day in intervals_days):
        raise ValueError("intervals_days must contain positive day values")

    interval_index = min(successful_retrievals, len(intervals_days) - 1)
    return reference_utc + timedelta(days=intervals_days[interval_index])


def select_next_learning_action(
    state: PracticeState,
    *,
    now: datetime,
) -> LearningAction:
    now_utc = _require_aware(now, name="now")

    if not state.target_skill_id.strip():
        raise ValueError("target_skill_id must not be empty")
    if not 0.0 <= state.mastery_probability <= 1.0:
        raise ValueError("mastery_probability must be between 0 and 1")
    if not 0.0 <= state.confidence <= 1.0:
        raise ValueError("confidence must be between 0 and 1")
    if state.consecutive_incorrect < 0 or state.consecutive_correct < 0:
        raise ValueError("streak counts must be >= 0")
    if state.successful_retrievals < 0:
        raise ValueError("successful_retrievals must be >= 0")

    prerequisite_gaps = tuple(
        sorted(
            {
                gap.strip()
                for gap in state.prerequisite_gaps
                if gap.strip()
            }
        )
    )

    if prerequisite_gaps:
        return LearningAction(
            action_type="PREREQUISITE_REMEDIATION",
            target_skill_id=prerequisite_gaps[0],
            reason_code="unresolved_prerequisite_gap",
        )

    if state.active_misconception_ids:
        return LearningAction(
            action_type="HINT",
            target_skill_id=state.target_skill_id,
            reason_code="active_misconception",
        )

    if state.consecutive_incorrect >= 2:
        return LearningAction(
            action_type="HINT",
            target_skill_id=state.target_skill_id,
            reason_code="repeated_incorrect_evidence",
        )

    if state.next_review_due_at is not None:
        due_at = _require_aware(
            state.next_review_due_at,
            name="next_review_due_at",
        )
        if now_utc >= due_at:
            return LearningAction(
                action_type="SPACED_REVIEW",
                target_skill_id=state.target_skill_id,
                reason_code="scheduled_review_due",
            )

    if (
        state.mastery_probability >= 0.85
        and state.confidence >= 0.65
    ):
        return LearningAction(
            action_type="HARDER_ITEM",
            target_skill_id=state.target_skill_id,
            reason_code="high_mastery_high_confidence",
        )

    if state.consecutive_correct >= 2:
        return LearningAction(
            action_type="HARDER_ITEM",
            target_skill_id=state.target_skill_id,
            reason_code="successful_recent_practice",
        )

    return LearningAction(
        action_type="PARALLEL_ITEM",
        target_skill_id=state.target_skill_id,
        reason_code="continue_same_skill_evidence_collection",
    )


def create_adaptive_practice_router() -> APIRouter:
    router = APIRouter(tags=["adaptive-practice"])

    @router.post(
        "/adaptive-practice/next-action",
        response_model=NextActionResponse,
    )
    def next_action(request: NextActionRequest) -> NextActionResponse:
        now = datetime.now(UTC)
        state = PracticeState(
            target_skill_id=request.target_skill_id,
            mastery_probability=request.mastery_probability,
            confidence=request.confidence,
            prerequisite_gaps=tuple(request.prerequisite_gaps),
            active_misconception_ids=tuple(request.active_misconception_ids),
            consecutive_incorrect=request.consecutive_incorrect,
            consecutive_correct=request.consecutive_correct,
            successful_retrievals=request.successful_retrievals,
            next_review_due_at=request.next_review_due_at,
        )
        action = select_next_learning_action(state, now=now)
        review_at = next_spaced_review_at(
            now,
            successful_retrievals=request.successful_retrievals,
        )
        return NextActionResponse(
            action_type=action.action_type,
            target_skill_id=action.target_skill_id,
            reason_code=action.reason_code,
            policy_version=action.policy_version,
            production_eligible=action.production_eligible,
            eligibility_reason=action.eligibility_reason,
            recommended_review_at=review_at,
        )

    return router
