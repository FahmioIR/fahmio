from datetime import datetime, timedelta, timezone

import pytest

from ai_learning_twin_learning_engine.teacher_intelligence import (
    POLICY_VERSION,
    TeacherIntelligenceEvidence,
    build_teacher_intelligence_snapshot,
)


BASE = datetime(
    2026,
    8,
    16,
    12,
    0,
    tzinfo=timezone.utc,
)


def evidence(
    *,
    evidence_id: str,
    skill_id: str,
    minute: int,
    mastery: float,
    confidence: float = 0.7,
    correct: bool = True,
    misconceptions: list[str] | None = None,
    learner_id: str = "learner-1",
    synthetic: bool = True,
) -> TeacherIntelligenceEvidence:
    return TeacherIntelligenceEvidence(
        evidence_id=evidence_id,
        learner_id=learner_id,
        skill_id=skill_id,
        observed_at=BASE + timedelta(minutes=minute),
        correct=correct,
        mastery_probability=mastery,
        confidence=confidence,
        misconception_ids=misconceptions or [],
        synthetic=synthetic,
    )


def test_empty_snapshot_is_deterministic_and_not_production_eligible():
    snapshot = build_teacher_intelligence_snapshot(
        [],
        learner_id="learner-1",
    )

    assert snapshot.policy_version == POLICY_VERSION
    assert snapshot.evidence_count == 0
    assert snapshot.skills_observed == 0
    assert snapshot.data_sufficiency == "none"
    assert snapshot.generated_at == datetime(
        1970,
        1,
        1,
        tzinfo=timezone.utc,
    )
    assert snapshot.production_eligible is False
    assert snapshot.high_stakes_eligible is False


def test_single_evidence_has_insufficient_trend_and_limited_data():
    snapshot = build_teacher_intelligence_snapshot(
        [
            evidence(
                evidence_id="e1",
                skill_id="skill-a",
                minute=0,
                mastery=0.55,
            )
        ],
        learner_id="learner-1",
    )

    skill = snapshot.skill_intelligence[0]

    assert skill.trend == "insufficient_data"
    assert snapshot.data_sufficiency == "limited"


def test_improving_mastery_trend_is_detected():
    snapshot = build_teacher_intelligence_snapshot(
        [
            evidence(
                evidence_id="e1",
                skill_id="skill-a",
                minute=0,
                mastery=0.40,
            ),
            evidence(
                evidence_id="e2",
                skill_id="skill-a",
                minute=10,
                mastery=0.55,
            ),
        ],
        learner_id="learner-1",
    )

    assert snapshot.skill_intelligence[0].trend == "improving"


def test_declining_mastery_trend_is_detected():
    snapshot = build_teacher_intelligence_snapshot(
        [
            evidence(
                evidence_id="e1",
                skill_id="skill-a",
                minute=0,
                mastery=0.78,
            ),
            evidence(
                evidence_id="e2",
                skill_id="skill-a",
                minute=10,
                mastery=0.60,
            ),
        ],
        learner_id="learner-1",
    )

    assert snapshot.skill_intelligence[0].trend == "declining"


def test_stable_mastery_trend_is_detected():
    snapshot = build_teacher_intelligence_snapshot(
        [
            evidence(
                evidence_id="e1",
                skill_id="skill-a",
                minute=0,
                mastery=0.61,
            ),
            evidence(
                evidence_id="e2",
                skill_id="skill-a",
                minute=10,
                mastery=0.65,
            ),
        ],
        learner_id="learner-1",
    )

    assert snapshot.skill_intelligence[0].trend == "stable"


def test_low_mastery_skill_is_ranked_as_priority():
    snapshot = build_teacher_intelligence_snapshot(
        [
            evidence(
                evidence_id="e1",
                skill_id="strong",
                minute=0,
                mastery=0.90,
                confidence=0.90,
                correct=True,
            ),
            evidence(
                evidence_id="e2",
                skill_id="weak",
                minute=1,
                mastery=0.25,
                confidence=0.40,
                correct=False,
            ),
        ],
        learner_id="learner-1",
    )

    assert snapshot.priority_skill_ids[0] == "weak"
    assert snapshot.strongest_skill_ids[0] == "strong"


def test_misconception_hotspots_are_counted_and_sorted():
    snapshot = build_teacher_intelligence_snapshot(
        [
            evidence(
                evidence_id="e1",
                skill_id="skill-a",
                minute=0,
                mastery=0.45,
                misconceptions=["m2", "m1"],
            ),
            evidence(
                evidence_id="e2",
                skill_id="skill-b",
                minute=1,
                mastery=0.50,
                misconceptions=["m1"],
            ),
        ],
        learner_id="learner-1",
    )

    assert [
        hotspot.misconception_id
        for hotspot in snapshot.misconception_hotspots
    ] == ["m1", "m2"]

    assert (
        snapshot.misconception_hotspots[0].evidence_count
        == 2
    )


def test_low_mastery_recommends_prerequisite_remediation():
    snapshot = build_teacher_intelligence_snapshot(
        [
            evidence(
                evidence_id="e1",
                skill_id="skill-a",
                minute=0,
                mastery=0.30,
                correct=False,
            )
        ],
        learner_id="learner-1",
    )

    assert (
        snapshot.recommended_actions[0].action
        == "prerequisite_remediation"
    )


def test_developing_mastery_recommends_hint():
    snapshot = build_teacher_intelligence_snapshot(
        [
            evidence(
                evidence_id="e1",
                skill_id="skill-a",
                minute=0,
                mastery=0.50,
            )
        ],
        learner_id="learner-1",
    )

    assert snapshot.recommended_actions[0].action == "hint"


def test_declining_mid_mastery_recommends_spaced_review():
    snapshot = build_teacher_intelligence_snapshot(
        [
            evidence(
                evidence_id="e1",
                skill_id="skill-a",
                minute=0,
                mastery=0.78,
            ),
            evidence(
                evidence_id="e2",
                skill_id="skill-a",
                minute=10,
                mastery=0.68,
            ),
        ],
        learner_id="learner-1",
    )

    assert (
        snapshot.recommended_actions[0].action
        == "spaced_review"
    )


def test_high_mastery_recommends_harder():
    snapshot = build_teacher_intelligence_snapshot(
        [
            evidence(
                evidence_id="e1",
                skill_id="skill-a",
                minute=0,
                mastery=0.88,
                confidence=0.90,
            )
        ],
        learner_id="learner-1",
    )

    assert snapshot.recommended_actions[0].action == "harder"


def test_mixed_learner_evidence_is_rejected():
    with pytest.raises(
        ValueError,
        match="exactly one learner",
    ):
        build_teacher_intelligence_snapshot(
            [
                evidence(
                    evidence_id="e1",
                    skill_id="skill-a",
                    minute=0,
                    mastery=0.50,
                    learner_id="learner-1",
                ),
                evidence(
                    evidence_id="e2",
                    skill_id="skill-a",
                    minute=1,
                    mastery=0.60,
                    learner_id="learner-2",
                ),
            ],
            learner_id="learner-1",
        )


def test_output_is_order_invariant_for_same_evidence():
    rows = [
        evidence(
            evidence_id="e1",
            skill_id="skill-a",
            minute=0,
            mastery=0.45,
            misconceptions=["m1"],
        ),
        evidence(
            evidence_id="e2",
            skill_id="skill-b",
            minute=2,
            mastery=0.82,
        ),
        evidence(
            evidence_id="e3",
            skill_id="skill-a",
            minute=3,
            mastery=0.60,
        ),
        evidence(
            evidence_id="e4",
            skill_id="skill-b",
            minute=4,
            mastery=0.86,
        ),
    ]

    first = build_teacher_intelligence_snapshot(
        rows,
        learner_id="learner-1",
    )

    second = build_teacher_intelligence_snapshot(
        list(reversed(rows)),
        learner_id="learner-1",
    )

    assert first.model_dump() == second.model_dump()
    assert first.data_sufficiency == "sufficient"


def test_real_evidence_does_not_enable_production_or_high_stakes():
    snapshot = build_teacher_intelligence_snapshot(
        [
            evidence(
                evidence_id="e1",
                skill_id="skill-a",
                minute=0,
                mastery=0.70,
                synthetic=False,
            )
        ],
        learner_id="learner-1",
    )

    assert snapshot.synthetic is False
    assert snapshot.production_eligible is False
    assert snapshot.high_stakes_eligible is False
