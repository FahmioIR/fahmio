from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient

from ai_learning_twin_learning_engine.socratic_tutor import (
    POLICY_VERSION,
    SocraticTutorRequest,
    _choose_response,
    create_socratic_tutor_router,
)


def test_baseline_probe_never_reveals_answer() -> None:
    response = _choose_response(
        SocraticTutorRequest(
            session_id="ses_m40_12345678",
            target_skill_id="IR-MATH-G8-NUM-004",
            learner_message="نمی‌دانم از کجا شروع کنم",
            synthetic=True,
        )
    )

    assert response.policy_version == POLICY_VERSION
    assert response.mode == "probe"
    assert response.answer_revealed is False
    assert response.production_eligible is False
    assert response.high_stakes_eligible is False
    assert response.llm_provider == "none"


def test_incorrect_with_misconception_uses_misconception_probe() -> None:
    response = _choose_response(
        SocraticTutorRequest(
            session_id="ses_m40_12345678",
            target_skill_id="IR-MATH-G8-NUM-004",
            learner_message="من علامت را جابه‌جا کردم",
            evidence_correct=False,
            misconception_ids=["sign-confusion"],
            synthetic=True,
        )
    )

    assert response.mode == "misconception_probe"
    assert response.next_prompt_type == "challenge_assumption"
    assert response.answer_revealed is False


def test_high_mastery_correct_evidence_uses_transfer_prompt() -> None:
    response = _choose_response(
        SocraticTutorRequest(
            session_id="ses_m40_12345678",
            target_skill_id="IR-MATH-G8-NUM-004",
            learner_message="روش را توضیح دادم",
            evidence_correct=True,
            mastery_probability=0.9,
            confidence=0.8,
            synthetic=True,
        )
    )

    assert response.mode == "transfer"
    assert response.next_prompt_type == "transfer_variation"


def test_hint_levels_escalate_without_answer_key() -> None:
    messages: list[str] = []

    for level in (1, 2, 3):
        response = _choose_response(
            SocraticTutorRequest(
                session_id="ses_m40_12345678",
                target_skill_id="IR-MATH-G8-NUM-004",
                learner_message="راهنمایی می‌خواهم",
                hint_level=level,
                synthetic=True,
            )
        )
        assert response.mode == "hint"
        assert response.answer_revealed is False
        messages.append(response.tutor_message_fa)

    assert len(set(messages)) == 3


def test_api_accepts_real_state_request_but_keeps_response_non_production() -> None:
    app = FastAPI()
    app.include_router(create_socratic_tutor_router())
    client = TestClient(app)

    response = client.post(
        "/v1/socratic-tutor/respond",
        json={
            "session_id": "ses_m40_12345678",
            "target_skill_id": "IR-MATH-G8-NUM-004",
            "learner_message": "تست",
            "synthetic": False,
        },
    )

    assert response.status_code == 200

    payload = response.json()

    assert payload["synthetic"] is True
    assert payload["production_eligible"] is False
    assert payload["high_stakes_eligible"] is False


def test_api_response_contract_is_explicitly_non_production() -> None:
    app = FastAPI()
    app.include_router(create_socratic_tutor_router())
    client = TestClient(app)

    response = client.post(
        "/v1/socratic-tutor/respond",
        json={
            "session_id": "ses_m40_12345678",
            "target_skill_id": "IR-MATH-G8-NUM-004",
            "learner_message": "قدم اول چیست؟",
            "synthetic": True,
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["policy_version"] == POLICY_VERSION
    assert payload["synthetic"] is True
    assert payload["production_eligible"] is False
    assert payload["high_stakes_eligible"] is False
    assert payload["answer_revealed"] is False
    assert payload["llm_provider"] == "none"
