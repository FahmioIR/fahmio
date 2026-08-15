from datetime import UTC, datetime, timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from ai_learning_twin_learning_engine.adaptive_practice import (
    POLICY_VERSION,
    PracticeState,
    create_adaptive_practice_router,
    next_spaced_review_at,
    select_next_learning_action,
)


NOW = datetime(2026, 8, 15, 12, 0, tzinfo=UTC)


def action(**overrides):
    values = {
        "target_skill_id": "IR-MATH-G8-ALG-001",
        "mastery_probability": 0.55,
        "confidence": 0.45,
    }
    values.update(overrides)
    return select_next_learning_action(
        PracticeState(**values),
        now=NOW,
    )


def test_prerequisite_gap_has_highest_priority():
    result = action(
        prerequisite_gaps=(
            "IR-MATH-G8-NUM-002",
            "IR-MATH-G8-NUM-001",
        ),
        active_misconception_ids=("MIS-001",),
        consecutive_incorrect=4,
    )
    assert result.action_type == "PREREQUISITE_REMEDIATION"
    assert result.target_skill_id == "IR-MATH-G8-NUM-001"
    assert result.reason_code == "unresolved_prerequisite_gap"


def test_active_misconception_selects_hint():
    result = action(active_misconception_ids=("MIS-001",))
    assert result.action_type == "HINT"
    assert result.reason_code == "active_misconception"


def test_repeated_incorrect_selects_hint():
    result = action(consecutive_incorrect=2)
    assert result.action_type == "HINT"
    assert result.reason_code == "repeated_incorrect_evidence"


def test_due_review_selects_spaced_review():
    result = action(next_review_due_at=NOW - timedelta(seconds=1))
    assert result.action_type == "SPACED_REVIEW"
    assert result.reason_code == "scheduled_review_due"


def test_high_mastery_and_confidence_selects_harder_item():
    result = action(mastery_probability=0.90, confidence=0.80)
    assert result.action_type == "HARDER_ITEM"
    assert result.reason_code == "high_mastery_high_confidence"


def test_successful_recent_practice_selects_harder_item():
    result = action(consecutive_correct=2)
    assert result.action_type == "HARDER_ITEM"
    assert result.reason_code == "successful_recent_practice"


def test_default_selects_parallel_item():
    result = action()
    assert result.action_type == "PARALLEL_ITEM"
    assert result.reason_code == "continue_same_skill_evidence_collection"


def test_spaced_review_schedule_progresses_and_caps():
    assert next_spaced_review_at(
        NOW,
        successful_retrievals=0,
    ) == NOW + timedelta(days=1)
    assert next_spaced_review_at(
        NOW,
        successful_retrievals=1,
    ) == NOW + timedelta(days=3)
    assert next_spaced_review_at(
        NOW,
        successful_retrievals=2,
    ) == NOW + timedelta(days=7)
    assert next_spaced_review_at(
        NOW,
        successful_retrievals=99,
    ) == NOW + timedelta(days=30)


def test_naive_datetime_is_rejected():
    with pytest.raises(ValueError, match="timezone-aware"):
        select_next_learning_action(
            PracticeState(
                target_skill_id="IR-MATH-G8-ALG-001",
                mastery_probability=0.5,
                confidence=0.5,
            ),
            now=datetime(2026, 8, 15, 12, 0),
        )


def test_policy_result_is_development_only():
    result = action()
    assert result.policy_version == POLICY_VERSION
    assert result.production_eligible is False
    assert result.eligibility_reason == "teacher_review_pending_development_only"


def test_api_contract_is_development_only_and_contains_no_answer_key():
    app = FastAPI()
    app.include_router(create_adaptive_practice_router())
    client = TestClient(app)

    response = client.post(
        "/adaptive-practice/next-action",
        json={
            "target_skill_id": "IR-MATH-G8-ALG-001",
            "mastery_probability": 0.55,
            "confidence": 0.45,
            "prerequisite_gaps": [],
            "active_misconception_ids": [],
            "consecutive_incorrect": 0,
            "consecutive_correct": 0,
            "successful_retrievals": 0,
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["action_type"] == "PARALLEL_ITEM"
    assert payload["policy_version"] == POLICY_VERSION
    assert payload["production_eligible"] is False
    assert payload["eligibility_reason"] == "teacher_review_pending_development_only"
    assert "correct_option_index" not in payload
    assert "student_id" not in payload
    assert "learner_pseudonym" not in payload
