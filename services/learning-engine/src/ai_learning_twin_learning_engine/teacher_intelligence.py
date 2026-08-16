from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timezone
from typing import Literal, Sequence

from pydantic import BaseModel, ConfigDict, Field


POLICY_VERSION = "m5-teacher-intelligence-0.1"

Trend = Literal[
    "insufficient_data",
    "improving",
    "stable",
    "declining",
]

LearningAction = Literal[
    "harder",
    "parallel",
    "hint",
    "prerequisite_remediation",
    "spaced_review",
]

DataSufficiency = Literal[
    "none",
    "limited",
    "sufficient",
]


class TeacherIntelligenceEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid")

    evidence_id: str = Field(min_length=1)
    learner_id: str = Field(min_length=1)
    skill_id: str = Field(min_length=1)
    observed_at: datetime
    correct: bool
    mastery_probability: float = Field(ge=0.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0)
    misconception_ids: list[str] = Field(default_factory=list)
    synthetic: bool = True


class SkillIntelligence(BaseModel):
    model_config = ConfigDict(extra="forbid")

    skill_id: str
    evidence_count: int = Field(ge=1)
    latest_mastery_probability: float = Field(ge=0.0, le=1.0)
    accuracy_rate: float = Field(ge=0.0, le=1.0)
    average_confidence: float = Field(ge=0.0, le=1.0)
    trend: Trend
    misconception_ids: list[str]
    priority_score: float = Field(ge=0.0, le=1.0)


class MisconceptionHotspot(BaseModel):
    model_config = ConfigDict(extra="forbid")

    misconception_id: str
    evidence_count: int = Field(ge=1)
    affected_skill_ids: list[str]


class TeacherRecommendedAction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    skill_id: str
    action: LearningAction
    reason_code: str
    priority_score: float = Field(ge=0.0, le=1.0)


class LearnerTeacherIntelligenceSnapshot(BaseModel):
    model_config = ConfigDict(extra="forbid")

    policy_version: str = POLICY_VERSION
    learner_id: str
    generated_at: datetime
    evidence_count: int = Field(ge=0)
    skills_observed: int = Field(ge=0)
    skill_intelligence: list[SkillIntelligence]
    strongest_skill_ids: list[str]
    priority_skill_ids: list[str]
    misconception_hotspots: list[MisconceptionHotspot]
    recommended_actions: list[TeacherRecommendedAction]
    data_sufficiency: DataSufficiency
    synthetic: bool
    production_eligible: bool = False
    high_stakes_eligible: bool = False


def _utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


def _trend(
    rows: Sequence[TeacherIntelligenceEvidence],
) -> Trend:
    if len(rows) < 2:
        return "insufficient_data"

    delta = (
        rows[-1].mastery_probability
        - rows[0].mastery_probability
    )

    if delta >= 0.08:
        return "improving"

    if delta <= -0.08:
        return "declining"

    return "stable"


def _priority_score(
    *,
    mastery: float,
    accuracy: float,
    confidence: float,
    misconception_count: int,
) -> float:
    misconception_pressure = min(
        1.0,
        misconception_count / 2.0,
    )

    score = (
        ((1.0 - mastery) * 0.55)
        + ((1.0 - accuracy) * 0.25)
        + ((1.0 - confidence) * 0.10)
        + (misconception_pressure * 0.10)
    )

    return round(
        min(1.0, max(0.0, score)),
        6,
    )


def _recommended_action(
    skill: SkillIntelligence,
) -> tuple[LearningAction, str]:
    if (
        skill.latest_mastery_probability < 0.40
        or (
            skill.misconception_ids
            and skill.latest_mastery_probability < 0.80
        )
    ):
        return (
            "prerequisite_remediation",
            "low_mastery_or_misconception",
        )

    if skill.latest_mastery_probability < 0.60:
        return (
            "hint",
            "developing_mastery",
        )

    if skill.trend == "declining":
        return (
            "spaced_review",
            "declining_mastery_trend",
        )

    if skill.latest_mastery_probability < 0.80:
        return (
            "parallel",
            "consolidate_before_harder",
        )

    return (
        "harder",
        "high_mastery_ready_for_challenge",
    )


def _data_sufficiency(
    *,
    evidence_count: int,
    skills_observed: int,
) -> DataSufficiency:
    if evidence_count == 0:
        return "none"

    if evidence_count < 4 or skills_observed < 2:
        return "limited"

    return "sufficient"


def build_teacher_intelligence_snapshot(
    evidence: Sequence[TeacherIntelligenceEvidence],
    *,
    learner_id: str,
    generated_at: datetime | None = None,
) -> LearnerTeacherIntelligenceSnapshot:
    rows = list(evidence)

    foreign_learners = sorted(
        {
            row.learner_id
            for row in rows
            if row.learner_id != learner_id
        }
    )

    if foreign_learners:
        raise ValueError(
            "teacher intelligence evidence must belong "
            "to exactly one learner"
        )

    normalized = sorted(
        rows,
        key=lambda row: (
            _utc(row.observed_at),
            row.evidence_id,
        ),
    )

    if generated_at is None:
        generated_at = (
            _utc(normalized[-1].observed_at)
            if normalized
            else datetime(
                1970,
                1,
                1,
                tzinfo=timezone.utc,
            )
        )
    else:
        generated_at = _utc(generated_at)

    by_skill: dict[
        str,
        list[TeacherIntelligenceEvidence],
    ] = defaultdict(list)

    for row in normalized:
        by_skill[row.skill_id].append(row)

    skill_rows: list[SkillIntelligence] = []

    for skill_id in sorted(by_skill):
        skill_evidence = by_skill[skill_id]

        latest_mastery = (
            skill_evidence[-1].mastery_probability
        )

        accuracy = (
            sum(
                1
                for row in skill_evidence
                if row.correct
            )
            / len(skill_evidence)
        )

        average_confidence = (
            sum(
                row.confidence
                for row in skill_evidence
            )
            / len(skill_evidence)
        )

        misconceptions = sorted(
            {
                misconception_id
                for row in skill_evidence
                for misconception_id in row.misconception_ids
                if misconception_id
            }
        )

        skill_rows.append(
            SkillIntelligence(
                skill_id=skill_id,
                evidence_count=len(skill_evidence),
                latest_mastery_probability=round(
                    latest_mastery,
                    6,
                ),
                accuracy_rate=round(
                    accuracy,
                    6,
                ),
                average_confidence=round(
                    average_confidence,
                    6,
                ),
                trend=_trend(skill_evidence),
                misconception_ids=misconceptions,
                priority_score=_priority_score(
                    mastery=latest_mastery,
                    accuracy=accuracy,
                    confidence=average_confidence,
                    misconception_count=len(
                        misconceptions
                    ),
                ),
            )
        )

    priority_sorted = sorted(
        skill_rows,
        key=lambda skill: (
            -skill.priority_score,
            skill.skill_id,
        ),
    )

    strongest_sorted = sorted(
        skill_rows,
        key=lambda skill: (
            -skill.latest_mastery_probability,
            -skill.accuracy_rate,
            -skill.average_confidence,
            skill.skill_id,
        ),
    )

    misconception_counts: Counter[str] = Counter()
    misconception_skills: dict[
        str,
        set[str],
    ] = defaultdict(set)

    for row in normalized:
        for misconception_id in row.misconception_ids:
            if not misconception_id:
                continue

            misconception_counts[misconception_id] += 1
            misconception_skills[
                misconception_id
            ].add(row.skill_id)

    hotspots = [
        MisconceptionHotspot(
            misconception_id=misconception_id,
            evidence_count=count,
            affected_skill_ids=sorted(
                misconception_skills[
                    misconception_id
                ]
            ),
        )
        for misconception_id, count in sorted(
            misconception_counts.items(),
            key=lambda item: (
                -item[1],
                item[0],
            ),
        )
    ]

    actions = []

    for skill in priority_sorted:
        action, reason_code = _recommended_action(
            skill
        )

        actions.append(
            TeacherRecommendedAction(
                skill_id=skill.skill_id,
                action=action,
                reason_code=reason_code,
                priority_score=skill.priority_score,
            )
        )

    return LearnerTeacherIntelligenceSnapshot(
        learner_id=learner_id,
        generated_at=generated_at,
        evidence_count=len(normalized),
        skills_observed=len(skill_rows),
        skill_intelligence=sorted(
            skill_rows,
            key=lambda skill: skill.skill_id,
        ),
        strongest_skill_ids=[
            skill.skill_id
            for skill in strongest_sorted
        ],
        priority_skill_ids=[
            skill.skill_id
            for skill in priority_sorted
        ],
        misconception_hotspots=hotspots,
        recommended_actions=actions,
        data_sufficiency=_data_sufficiency(
            evidence_count=len(normalized),
            skills_observed=len(skill_rows),
        ),
        synthetic=all(
            row.synthetic
            for row in normalized
        ),
        production_eligible=False,
        high_stakes_eligible=False,
    )
