from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import ai_learning_twin_learning_engine.teacher_intelligence_api as api
from ai_learning_twin_learning_engine.teacher_attention_queue import (
    ATTENTION_QUEUE_POLICY_VERSION,
    TeacherAttentionCandidate,
    build_teacher_attention_queue,
)
from ai_learning_twin_learning_engine.teacher_intelligence import (
    LearnerTeacherIntelligenceSnapshot,
    SkillIntelligence,
    TeacherRecommendedAction,
)


SECRET = "q" * 64


def skill(
    skill_id: str,
    *,
    score: float,
    mastery: float = 0.50,
    accuracy: float = 0.60,
    confidence: float = 0.70,
    trend: str = "stable",
):
    return SkillIntelligence(
        skill_id=skill_id,
        evidence_count=4,
        latest_mastery_probability=mastery,
        accuracy_rate=accuracy,
        average_confidence=confidence,
        trend=trend,
        misconception_ids=[],
        priority_score=score,
    )


def action(
    skill_id: str,
    *,
    score: float,
    action_name: str = "hint",
    reason_code: str = "developing_mastery",
):
    return TeacherRecommendedAction(
        skill_id=skill_id,
        action=action_name,
        reason_code=reason_code,
        priority_score=score,
    )


def snapshot(
    learner_id: str,
    *,
    skills,
    actions=None,
    evidence_count: int = 8,
    data_sufficiency: str = "sufficient",
):
    skills = list(skills)
    actions = list(actions or [])

    return LearnerTeacherIntelligenceSnapshot(
        policy_version="test",
        learner_id=learner_id,
        generated_at=datetime(
            2026,
            8,
            17,
            tzinfo=UTC,
        ),
        evidence_count=evidence_count,
        skills_observed=len(skills),
        skill_intelligence=skills,
        strongest_skill_ids=[],
        priority_skill_ids=[
            row.skill_id
            for row in sorted(
                skills,
                key=lambda row: (
                    -row.priority_score,
                    row.skill_id,
                ),
            )
        ],
        misconception_hotspots=[],
        recommended_actions=actions,
        data_sufficiency=data_sufficiency,
        synthetic=True,
        production_eligible=False,
        high_stakes_eligible=False,
    )


def ready_candidate(
    learner_id: str,
    *,
    skills,
    actions=None,
):
    return TeacherAttentionCandidate(
        learner_id=learner_id,
        status="ready",
        snapshot=snapshot(
            learner_id,
            skills=skills,
            actions=actions,
        ),
    )


def no_sessions_candidate(
    learner_id: str,
):
    return TeacherAttentionCandidate(
        learner_id=learner_id,
        status="no_persisted_sessions",
        snapshot=None,
    )


def token(
    learner_ids,
):
    now = datetime.now(UTC)

    return api.issue_teacher_intelligence_token(
        teacher_id="teacher-1",
        learner_ids=learner_ids,
        issued_at=now,
        expires_at=(
            now + timedelta(hours=1)
        ),
        secret=SECRET,
    )


def auth_header(
    value: str,
):
    return {
        "Authorization": (
            f"Bearer {value}"
        )
    }


def build_client(
    monkeypatch,
    *,
    snapshots,
    calls,
    enabled: bool = True,
):
    if enabled:
        monkeypatch.setenv(
            "ALT_TEACHER_INTELLIGENCE_ENABLED",
            "true",
        )
    else:
        monkeypatch.delenv(
            "ALT_TEACHER_INTELLIGENCE_ENABLED",
            raising=False,
        )

    monkeypatch.setenv(
        "ALT_TEACHER_INTELLIGENCE_AUTH_SECRET",
        SECRET,
    )

    api.configure_teacher_intelligence_persistence(
        object()
    )

    def fake_builder(
        repository,
        *,
        learner_id,
        limit,
        generated_at,
    ):
        calls.append(
            (
                learner_id,
                limit,
            )
        )

        return snapshots[
            learner_id
        ]

    monkeypatch.setattr(
        api,
        "build_discovered_persisted_teacher_intelligence_snapshot",
        fake_builder,
    )

    app = FastAPI()
    app.include_router(api.router)

    return TestClient(app)


@pytest.fixture(autouse=True)
def reset_repository():
    api.configure_teacher_intelligence_persistence(
        None
    )

    yield

    api.configure_teacher_intelligence_persistence(
        None
    )


def test_policy_version_is_explicit():
    assert (
        ATTENTION_QUEUE_POLICY_VERSION
        == "m5.6-teacher-attention-queue-0.1"
    )


def test_higher_existing_priority_score_ranks_first():
    result = build_teacher_attention_queue(
        [
            ready_candidate(
                "lrn_low",
                skills=[
                    skill(
                        "skill-a",
                        score=0.40,
                    )
                ],
            ),
            ready_candidate(
                "lrn_high",
                skills=[
                    skill(
                        "skill-b",
                        score=0.90,
                    )
                ],
            ),
        ]
    )

    assert [
        item.learner_id
        for item in result.items
    ] == [
        "lrn_high",
        "lrn_low",
    ]


def test_cross_learner_score_tie_uses_learner_id():
    result = build_teacher_attention_queue(
        [
            ready_candidate(
                "lrn_b",
                skills=[
                    skill(
                        "skill-a",
                        score=0.70,
                    )
                ],
            ),
            ready_candidate(
                "lrn_a",
                skills=[
                    skill(
                        "skill-b",
                        score=0.70,
                    )
                ],
            ),
        ]
    )

    assert [
        item.learner_id
        for item in result.items
    ] == [
        "lrn_a",
        "lrn_b",
    ]


def test_top_skill_reuses_existing_priority_ordering():
    result = build_teacher_attention_queue(
        [
            ready_candidate(
                "lrn_a",
                skills=[
                    skill(
                        "skill-low",
                        score=0.20,
                    ),
                    skill(
                        "skill-high",
                        score=0.85,
                    ),
                ],
            )
        ]
    )

    assert result.items[0].priority_skill_id == "skill-high"
    assert result.items[0].attention_score == 0.85


def test_top_skill_score_tie_uses_skill_id():
    result = build_teacher_attention_queue(
        [
            ready_candidate(
                "lrn_a",
                skills=[
                    skill(
                        "skill-b",
                        score=0.75,
                    ),
                    skill(
                        "skill-a",
                        score=0.75,
                    ),
                ],
            )
        ]
    )

    assert result.items[0].priority_skill_id == "skill-a"


def test_attention_score_is_not_recomputed():
    row = skill(
        "skill-a",
        score=0.731245,
        mastery=0.99,
        accuracy=0.99,
        confidence=0.99,
    )

    result = build_teacher_attention_queue(
        [
            ready_candidate(
                "lrn_a",
                skills=[row],
            )
        ]
    )

    assert result.items[0].attention_score == 0.731245


def test_recommended_action_matches_priority_skill():
    result = build_teacher_attention_queue(
        [
            ready_candidate(
                "lrn_a",
                skills=[
                    skill(
                        "skill-a",
                        score=0.80,
                    ),
                    skill(
                        "skill-b",
                        score=0.20,
                    ),
                ],
                actions=[
                    action(
                        "skill-b",
                        score=0.20,
                        action_name="harder",
                        reason_code="other",
                    ),
                    action(
                        "skill-a",
                        score=0.80,
                        action_name="hint",
                        reason_code="developing_mastery",
                    ),
                ],
            )
        ]
    )

    item = result.items[0]

    assert item.recommended_action == "hint"
    assert item.reason_code == "developing_mastery"


def test_priority_skill_explanation_surfaces_existing_signals():
    result = build_teacher_attention_queue(
        [
            ready_candidate(
                "lrn_a",
                skills=[
                    skill(
                        "skill-a",
                        score=0.81,
                        mastery=0.31,
                        accuracy=0.42,
                        confidence=0.53,
                        trend="declining",
                    )
                ],
            )
        ]
    )

    item = result.items[0]

    assert item.priority_skill_mastery_probability == 0.31
    assert item.priority_skill_accuracy_rate == 0.42
    assert item.priority_skill_average_confidence == 0.53
    assert item.priority_skill_trend == "declining"


def test_no_persisted_sessions_rank_after_scored_learners():
    result = build_teacher_attention_queue(
        [
            no_sessions_candidate(
                "lrn_a"
            ),
            ready_candidate(
                "lrn_b",
                skills=[
                    skill(
                        "skill-a",
                        score=0.10,
                    )
                ],
            ),
        ]
    )

    assert [
        item.learner_id
        for item in result.items
    ] == [
        "lrn_b",
        "lrn_a",
    ]


def test_no_skill_evidence_rank_after_scored_learners():
    empty = TeacherAttentionCandidate(
        learner_id="lrn_a",
        status="ready",
        snapshot=snapshot(
            "lrn_a",
            skills=[],
            evidence_count=0,
            data_sufficiency="none",
        ),
    )

    result = build_teacher_attention_queue(
        [
            empty,
            ready_candidate(
                "lrn_b",
                skills=[
                    skill(
                        "skill-a",
                        score=0.05,
                    )
                ],
            ),
        ]
    )

    assert [
        item.status
        for item in result.items
    ] == [
        "ready",
        "no_skill_evidence",
    ]


def test_unscored_ties_use_learner_id_only():
    result = build_teacher_attention_queue(
        [
            no_sessions_candidate(
                "lrn_z"
            ),
            no_sessions_candidate(
                "lrn_a"
            ),
        ]
    )

    assert [
        item.learner_id
        for item in result.items
    ] == [
        "lrn_a",
        "lrn_z",
    ]


def test_queue_counts_are_explicit():
    empty = TeacherAttentionCandidate(
        learner_id="lrn_empty",
        status="ready",
        snapshot=snapshot(
            "lrn_empty",
            skills=[],
            evidence_count=0,
            data_sufficiency="none",
        ),
    )

    result = build_teacher_attention_queue(
        [
            ready_candidate(
                "lrn_ready",
                skills=[
                    skill(
                        "skill-a",
                        score=0.50,
                    )
                ],
            ),
            no_sessions_candidate(
                "lrn_none"
            ),
            empty,
        ]
    )

    assert result.scored_count == 1
    assert result.unscored_count == 2
    assert result.no_persisted_sessions_count == 1
    assert result.no_skill_evidence_count == 1
    assert result.production_eligible is False
    assert result.high_stakes_eligible is False


def test_ready_candidate_without_snapshot_is_rejected():
    candidate = TeacherAttentionCandidate(
        learner_id="lrn_a",
        status="ready",
        snapshot=None,
    )

    with pytest.raises(ValueError):
        build_teacher_attention_queue(
            [candidate]
        )


def test_repeated_queue_build_is_deterministic():
    candidates = [
        ready_candidate(
            "lrn_b",
            skills=[
                skill(
                    "skill-b",
                    score=0.70,
                )
            ],
        ),
        ready_candidate(
            "lrn_a",
            skills=[
                skill(
                    "skill-a",
                    score=0.70,
                )
            ],
        ),
    ]

    first = build_teacher_attention_queue(
        candidates
    ).model_dump()

    second = build_teacher_attention_queue(
        candidates
    ).model_dump()

    assert first == second


def test_rank_is_one_based_and_total_ordered():
    result = build_teacher_attention_queue(
        [
            ready_candidate(
                "lrn_a",
                skills=[
                    skill(
                        "skill-a",
                        score=0.8,
                    )
                ],
            ),
            ready_candidate(
                "lrn_b",
                skills=[
                    skill(
                        "skill-b",
                        score=0.7,
                    )
                ],
            ),
            no_sessions_candidate(
                "lrn_c"
            ),
        ]
    )

    assert [
        item.rank
        for item in result.items
    ] == [
        1,
        2,
        3,
    ]


def test_queue_preserves_no_new_pedagogical_weighting():
    row = skill(
        "skill-a",
        score=0.612345,
        mastery=0.01,
        accuracy=0.99,
        confidence=0.02,
    )

    result = build_teacher_attention_queue(
        [
            ready_candidate(
                "lrn_a",
                skills=[row],
            )
        ]
    )

    assert result.items[0].attention_score == row.priority_score


def test_attention_queue_endpoint_reuses_m5_5_overview_boundary(
    monkeypatch,
):
    calls = []

    snapshots = {
        "lrn_a": snapshot(
            "lrn_a",
            skills=[
                skill(
                    "skill-a",
                    score=0.40,
                )
            ],
        ),
        "lrn_b": snapshot(
            "lrn_b",
            skills=[
                skill(
                    "skill-b",
                    score=0.90,
                )
            ],
        ),
    }

    client = build_client(
        monkeypatch,
        snapshots=snapshots,
        calls=calls,
    )

    response = client.post(
        "/v1/teacher-intelligence/attention-queue",
        json={
            "learner_ids": [
                "lrn_a",
                "lrn_b",
            ],
            "session_limit": 7,
        },
        headers=auth_header(
            token(
                [
                    "lrn_a",
                    "lrn_b",
                ]
            )
        ),
    )

    assert response.status_code == 200

    payload = response.json()

    assert payload["teacher_id"] == "teacher-1"
    assert payload["scope_verified"] is True
    assert payload["requested_count"] == 2
    assert [
        item["learner_id"]
        for item in payload["queue"]["items"]
    ] == [
        "lrn_b",
        "lrn_a",
    ]
    assert calls == [
        ("lrn_a", 7),
        ("lrn_b", 7),
    ]


def test_attention_queue_out_of_scope_batch_has_zero_discovery_reads(
    monkeypatch,
):
    calls = []

    client = build_client(
        monkeypatch,
        snapshots={},
        calls=calls,
    )

    response = client.post(
        "/v1/teacher-intelligence/attention-queue",
        json={
            "learner_ids": [
                "lrn_a",
                "lrn_out",
            ],
        },
        headers=auth_header(
            token(
                [
                    "lrn_a",
                    "lrn_b",
                ]
            )
        ),
    )

    assert response.status_code == 403
    assert calls == []


def test_attention_queue_batch_above_existing_limit_has_zero_reads(
    monkeypatch,
):
    calls = []

    learner_ids = [
        f"lrn_{index:02d}"
        for index in range(
            api.MAX_TEACHER_OVERVIEW_LEARNERS + 1
        )
    ]

    client = build_client(
        monkeypatch,
        snapshots={},
        calls=calls,
    )

    response = client.post(
        "/v1/teacher-intelligence/attention-queue",
        json={
            "learner_ids": learner_ids,
        },
        headers=auth_header(
            token(learner_ids)
        ),
    )

    assert response.status_code == 422
    assert calls == []


def test_attention_queue_duplicate_learner_has_zero_reads(
    monkeypatch,
):
    calls = []

    client = build_client(
        monkeypatch,
        snapshots={},
        calls=calls,
    )

    response = client.post(
        "/v1/teacher-intelligence/attention-queue",
        json={
            "learner_ids": [
                "lrn_a",
                "lrn_a",
            ],
        },
        headers=auth_header(
            token(["lrn_a"])
        ),
    )

    assert response.status_code == 422
    assert calls == []


def test_existing_discovered_overview_endpoint_is_preserved(
    monkeypatch,
):
    calls = []

    snapshots = {
        "lrn_a": snapshot(
            "lrn_a",
            skills=[
                skill(
                    "skill-a",
                    score=0.60,
                )
            ],
        ),
    }

    client = build_client(
        monkeypatch,
        snapshots=snapshots,
        calls=calls,
    )

    response = client.post(
        "/v1/teacher-intelligence/discovered-overview",
        json={
            "learner_ids": [
                "lrn_a"
            ],
        },
        headers=auth_header(
            token(["lrn_a"])
        ),
    )

    assert response.status_code == 200
    assert calls == [
        ("lrn_a", 25)
    ]


def test_attention_queue_disabled_before_discovery(
    monkeypatch,
):
    calls = []

    client = build_client(
        monkeypatch,
        snapshots={},
        calls=calls,
        enabled=False,
    )

    response = client.post(
        "/v1/teacher-intelligence/attention-queue",
        json={
            "learner_ids": [
                "lrn_a"
            ],
        },
    )

    assert response.status_code == 404
    assert calls == []
