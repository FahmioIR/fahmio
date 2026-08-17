from __future__ import annotations

from typing import Literal, Sequence

from pydantic import BaseModel, ConfigDict

from .teacher_intelligence import (
    DataSufficiency,
    LearnerTeacherIntelligenceSnapshot,
    LearningAction,
    Trend,
)


ATTENTION_QUEUE_POLICY_VERSION = (
    "m5.6-teacher-attention-queue-0.1"
)

TeacherAttentionCandidateStatus = Literal[
    "ready",
    "no_persisted_sessions",
]

TeacherAttentionQueueStatus = Literal[
    "ready",
    "no_persisted_sessions",
    "no_skill_evidence",
]


class TeacherAttentionCandidate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    learner_id: str
    status: TeacherAttentionCandidateStatus
    snapshot: LearnerTeacherIntelligenceSnapshot | None = None


class TeacherAttentionQueueItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rank: int
    learner_id: str
    status: TeacherAttentionQueueStatus
    attention_score: float | None
    priority_skill_id: str | None
    priority_skill_mastery_probability: float | None
    priority_skill_accuracy_rate: float | None
    priority_skill_average_confidence: float | None
    priority_skill_trend: Trend | None
    misconception_hotspot_count: int
    recommended_action: LearningAction | None
    reason_code: str | None
    data_sufficiency: DataSufficiency | None
    evidence_count: int


class TeacherAttentionQueueResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    policy_version: str
    scored_count: int
    unscored_count: int
    no_persisted_sessions_count: int
    no_skill_evidence_count: int
    production_eligible: bool
    high_stakes_eligible: bool
    items: list[TeacherAttentionQueueItem]


def _priority_skill(
    snapshot: LearnerTeacherIntelligenceSnapshot,
):
    if not snapshot.skill_intelligence:
        return None

    return sorted(
        snapshot.skill_intelligence,
        key=lambda skill: (
            -skill.priority_score,
            skill.skill_id,
        ),
    )[0]


def _recommended_action_for_skill(
    snapshot: LearnerTeacherIntelligenceSnapshot,
    *,
    skill_id: str,
):
    matches = [
        action
        for action in snapshot.recommended_actions
        if action.skill_id == skill_id
    ]

    if not matches:
        return None

    return sorted(
        matches,
        key=lambda action: (
            -action.priority_score,
            action.skill_id,
            action.reason_code,
        ),
    )[0]


def build_teacher_attention_queue(
    candidates: Sequence[TeacherAttentionCandidate],
) -> TeacherAttentionQueueResult:
    rows: list[dict[str, object]] = []
    no_persisted_sessions_count = 0
    no_skill_evidence_count = 0

    for candidate in candidates:
        if candidate.status == "no_persisted_sessions":
            no_persisted_sessions_count += 1

            rows.append(
                {
                    "learner_id": candidate.learner_id,
                    "status": "no_persisted_sessions",
                    "attention_score": None,
                    "priority_skill_id": None,
                    "priority_skill_mastery_probability": None,
                    "priority_skill_accuracy_rate": None,
                    "priority_skill_average_confidence": None,
                    "priority_skill_trend": None,
                    "misconception_hotspot_count": 0,
                    "recommended_action": None,
                    "reason_code": None,
                    "data_sufficiency": None,
                    "evidence_count": 0,
                }
            )
            continue

        snapshot = candidate.snapshot

        if snapshot is None:
            raise ValueError(
                "ready attention candidate requires a snapshot"
            )

        priority_skill = _priority_skill(snapshot)

        if priority_skill is None:
            no_skill_evidence_count += 1

            rows.append(
                {
                    "learner_id": candidate.learner_id,
                    "status": "no_skill_evidence",
                    "attention_score": None,
                    "priority_skill_id": None,
                    "priority_skill_mastery_probability": None,
                    "priority_skill_accuracy_rate": None,
                    "priority_skill_average_confidence": None,
                    "priority_skill_trend": None,
                    "misconception_hotspot_count": len(
                        snapshot.misconception_hotspots
                    ),
                    "recommended_action": None,
                    "reason_code": None,
                    "data_sufficiency": snapshot.data_sufficiency,
                    "evidence_count": snapshot.evidence_count,
                }
            )
            continue

        action = _recommended_action_for_skill(
            snapshot,
            skill_id=priority_skill.skill_id,
        )

        rows.append(
            {
                "learner_id": candidate.learner_id,
                "status": "ready",
                "attention_score": priority_skill.priority_score,
                "priority_skill_id": priority_skill.skill_id,
                "priority_skill_mastery_probability": (
                    priority_skill.latest_mastery_probability
                ),
                "priority_skill_accuracy_rate": (
                    priority_skill.accuracy_rate
                ),
                "priority_skill_average_confidence": (
                    priority_skill.average_confidence
                ),
                "priority_skill_trend": priority_skill.trend,
                "misconception_hotspot_count": len(
                    snapshot.misconception_hotspots
                ),
                "recommended_action": (
                    None if action is None else action.action
                ),
                "reason_code": (
                    None if action is None else action.reason_code
                ),
                "data_sufficiency": snapshot.data_sufficiency,
                "evidence_count": snapshot.evidence_count,
            }
        )

    def queue_key(row: dict[str, object]):
        score = row["attention_score"]
        numeric_score = (
            float(score)
            if score is not None
            else 0.0
        )

        return (
            score is None,
            -numeric_score,
            str(row["learner_id"]),
        )

    ordered_rows = sorted(
        rows,
        key=queue_key,
    )

    items = [
        TeacherAttentionQueueItem(
            rank=index,
            **row,
        )
        for index, row in enumerate(
            ordered_rows,
            start=1,
        )
    ]

    scored_count = sum(
        item.attention_score is not None
        for item in items
    )

    return TeacherAttentionQueueResult(
        policy_version=ATTENTION_QUEUE_POLICY_VERSION,
        scored_count=scored_count,
        unscored_count=len(items) - scored_count,
        no_persisted_sessions_count=(
            no_persisted_sessions_count
        ),
        no_skill_evidence_count=(
            no_skill_evidence_count
        ),
        production_eligible=False,
        high_stakes_eligible=False,
        items=items,
    )
