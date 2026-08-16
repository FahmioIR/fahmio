from __future__ import annotations

import json
from pathlib import Path

from ai_learning_twin_learning_engine.m36_live_persistence_probe import (
    PRACTICE_ITEM_ID,
    TARGET_SKILL_ID,
    _assert_session_response,
    create_probe_state,
)


def test_probe_state_uses_only_synthetic_pseudonyms() -> None:
    state = create_probe_state("https://api.example.test")

    assert state["session_id"].startswith("ses_m36_")
    assert state["learner_pseudonym"].startswith("lrn_m36_")
    assert state["create_idempotency_key"].startswith("idem_m36_create_")
    assert state["event_id"].startswith("evt_m36_")
    assert state["event_idempotency_key"].startswith("idem_m36_event_")
    assert state["target_skill_id"] == TARGET_SKILL_ID
    assert state["practice_item_id"] == PRACTICE_ITEM_ID
    assert "password" not in json.dumps(state).lower()
    assert "database_url" not in json.dumps(state).lower()


def test_session_response_requires_expected_backend() -> None:
    payload = {
        "persistence_backend": "postgres",
        "session_id": "ses_m36_12345678",
        "version": 1,
        "production_eligible": False,
        "high_stakes_eligible": False,
    }

    _assert_session_response(
        payload,
        expected_backend="postgres",
        expected_session_id="ses_m36_12345678",
        expected_version=1,
    )


def test_session_response_rejects_production_eligibility() -> None:
    payload = {
        "persistence_backend": "postgres",
        "session_id": "ses_m36_12345678",
        "version": 1,
        "production_eligible": True,
        "high_stakes_eligible": False,
    }

    try:
        _assert_session_response(
            payload,
            expected_backend="postgres",
            expected_session_id="ses_m36_12345678",
            expected_version=1,
        )
    except RuntimeError as exc:
        assert "production eligibility" in str(exc)
    else:
        raise AssertionError("production eligibility must remain false")
