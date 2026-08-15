from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient

from ai_learning_twin_learning_engine.adaptive_practice_evidence import (
    InMemoryPracticeEvidenceRepository,
)
from ai_learning_twin_learning_engine.adaptive_practice_runtime import (
    PRACTICE_RUNTIME_MODE,
    PRACTICE_RUNTIME_VERSION,
    create_adaptive_practice_runtime_router,
)


def client() -> TestClient:
    repository = InMemoryPracticeEvidenceRepository()
    app = FastAPI()
    app.include_router(
        create_adaptive_practice_runtime_router(repository)
    )
    return TestClient(app)


def create_payload() -> dict:
    return {
        "session_id": "ses_m34_12345678",
        "learner_pseudonym": "lrn_m34_12345678",
        "create_idempotency_key": "create_m34_12345678",
        "target_skill_id": "IR-MATH-G8-NUM-004",
        "mastery_probability": 0.50,
        "confidence": 0.25,
        "prerequisite_gaps": [],
        "synthetic": True,
    }


def evidence_payload(
    *,
    expected_version: int = 0,
    event_id: str = "evt_m34_12345678",
    idempotency_key: str = "idem_m34_12345678",
    correct: bool = True,
) -> dict:
    return {
        "expected_version": expected_version,
        "event_id": event_id,
        "idempotency_key": idempotency_key,
        "practice_item_id": "IR-MATH-G8-DIAG-CH01-004",
        "correct": correct,
        "mastery_probability": 0.62 if correct else 0.34,
        "confidence": 0.35,
        "misconception_ids": [] if correct else ["IR-MATH-G8-MIS-001"],
        "synthetic": True,
    }


def test_create_session_is_development_only_and_policy_connected() -> None:
    with client() as api:
        response = api.post(
            "/v1/adaptive-practice/sessions",
            json=create_payload(),
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["runtime_version"] == PRACTICE_RUNTIME_VERSION
    assert payload["runtime_mode"] == PRACTICE_RUNTIME_MODE
    assert payload["session_id"] == "ses_m34_12345678"
    assert payload["version"] == 0
    assert payload["action_type"] == "PARALLEL_ITEM"
    assert payload["production_eligible"] is False
    assert payload["high_stakes_eligible"] is False
    assert payload["eligibility_reason"] == (
        "teacher_review_pending_development_only"
    )


def test_create_session_idempotency_replays_same_snapshot() -> None:
    with client() as api:
        first = api.post(
            "/v1/adaptive-practice/sessions",
            json=create_payload(),
        )
        second = api.post(
            "/v1/adaptive-practice/sessions",
            json=create_payload(),
        )

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["session_id"] == second.json()["session_id"]
    assert second.json()["version"] == 0


def test_prerequisite_gap_surfaces_remediation_target() -> None:
    payload = create_payload()
    payload["prerequisite_gaps"] = ["IR-MATH-G8-NUM-001"]

    with client() as api:
        response = api.post(
            "/v1/adaptive-practice/sessions",
            json=payload,
        )

    assert response.status_code == 200
    body = response.json()
    assert body["action_type"] == "PREREQUISITE_REMEDIATION"
    assert body["action_target_skill_id"] == "IR-MATH-G8-NUM-001"
    assert body["reason_code"] == "unresolved_prerequisite_gap"


def test_evidence_append_updates_version_and_is_single_event() -> None:
    with client() as api:
        created = api.post(
            "/v1/adaptive-practice/sessions",
            json=create_payload(),
        )
        assert created.status_code == 200

        first = api.post(
            "/v1/adaptive-practice/sessions/"
            "ses_m34_12345678/evidence",
            json=evidence_payload(),
        )
        assert first.status_code == 200
        assert first.json()["version"] == 1
        assert first.json()["consecutive_correct"] == 1

        replay = api.post(
            "/v1/adaptive-practice/sessions/"
            "ses_m34_12345678/evidence",
            json=evidence_payload(),
        )

        assert replay.status_code == 200
        assert replay.json()["version"] == 1

        events = api.get(
            "/v1/adaptive-practice/sessions/"
            "ses_m34_12345678/events"
        )

    assert events.status_code == 200
    event_body = events.json()
    assert event_body["count"] == 1
    assert event_body["events"][0]["source"] == "adaptive_practice"
    assert event_body["events"][0]["production_eligible"] is False
    assert event_body["events"][0]["high_stakes_eligible"] is False


def test_exact_transport_replay_is_idempotent() -> None:
    with client() as api:
        api.post(
            "/v1/adaptive-practice/sessions",
            json=create_payload(),
        )

        body = evidence_payload()
        first = api.post(
            "/v1/adaptive-practice/sessions/"
            "ses_m34_12345678/evidence",
            json=body,
        )
        assert first.status_code == 200

        second = api.post(
            "/v1/adaptive-practice/sessions/"
            "ses_m34_12345678/evidence",
            json=body,
        )

        assert second.status_code == 200
        assert second.json()["version"] == first.json()["version"]
        assert (
            second.json()["mastery_probability"]
            == first.json()["mastery_probability"]
        )

        events = api.get(
            "/v1/adaptive-practice/sessions/"
            "ses_m34_12345678/events"
        ).json()

    assert events["count"] == 1


def test_reused_idempotency_key_with_different_payload_returns_409() -> None:
    with client() as api:
        api.post(
            "/v1/adaptive-practice/sessions",
            json=create_payload(),
        )

        original = evidence_payload()
        first = api.post(
            "/v1/adaptive-practice/sessions/"
            "ses_m34_12345678/evidence",
            json=original,
        )
        assert first.status_code == 200

        changed = dict(original)
        changed["correct"] = False
        changed["mastery_probability"] = 0.34

        conflict = api.post(
            "/v1/adaptive-practice/sessions/"
            "ses_m34_12345678/evidence",
            json=changed,
        )

    assert conflict.status_code == 409
    assert "idempotency_key" in conflict.json()["detail"]


def test_stale_new_idempotency_key_returns_409() -> None:
    with client() as api:
        api.post(
            "/v1/adaptive-practice/sessions",
            json=create_payload(),
        )

        first = api.post(
            "/v1/adaptive-practice/sessions/"
            "ses_m34_12345678/evidence",
            json=evidence_payload(),
        )
        assert first.status_code == 200

        stale = api.post(
            "/v1/adaptive-practice/sessions/"
            "ses_m34_12345678/evidence",
            json=evidence_payload(
                expected_version=0,
                event_id="evt_m34_87654321",
                idempotency_key="idem_m34_87654321",
                correct=False,
            ),
        )

    assert stale.status_code == 409
    assert "stale expected_version" in stale.json()["detail"]


def test_stale_expected_version_returns_409() -> None:
    with client() as api:
        api.post(
            "/v1/adaptive-practice/sessions",
            json=create_payload(),
        )
        response = api.post(
            "/v1/adaptive-practice/sessions/"
            "ses_m34_12345678/evidence",
            json=evidence_payload(expected_version=9),
        )

    assert response.status_code == 409
    assert "stale expected_version" in response.json()["detail"]


def test_non_synthetic_product_evidence_is_rejected() -> None:
    payload = create_payload()
    payload["synthetic"] = False

    with client() as api:
        response = api.post(
            "/v1/adaptive-practice/sessions",
            json=payload,
        )

    assert response.status_code == 422


def test_direct_pii_like_learner_identifier_is_rejected() -> None:
    payload = create_payload()
    payload["learner_pseudonym"] = "student@example.com"

    with client() as api:
        response = api.post(
            "/v1/adaptive-practice/sessions",
            json=payload,
        )

    assert response.status_code == 422


def test_unknown_session_returns_404() -> None:
    with client() as api:
        response = api.get(
            "/v1/adaptive-practice/sessions/ses_missing_12345678"
        )

    assert response.status_code == 404


def test_main_app_registers_m34_product_runtime_routes() -> None:
    from ai_learning_twin_learning_engine.main import app

    payload = create_payload()
    payload["session_id"] = "ses_m34_main_12345678"
    payload["learner_pseudonym"] = "lrn_m34_main_12345678"
    payload["create_idempotency_key"] = "create_m34_main_12345678"

    with TestClient(app) as api:
        created = api.post(
            "/v1/adaptive-practice/sessions",
            json=payload,
        )

        assert created.status_code == 200
        assert created.json()["session_id"] == payload["session_id"]

        loaded = api.get(
            "/v1/adaptive-practice/sessions/"
            "ses_m34_main_12345678"
        )
        assert loaded.status_code == 200

        appended = api.post(
            "/v1/adaptive-practice/sessions/"
            "ses_m34_main_12345678/evidence",
            json={
                "expected_version": 0,
                "event_id": "evt_m34_main_12345678",
                "idempotency_key": "idem_m34_main_12345678",
                "practice_item_id": "IR-MATH-G8-DIAG-CH01-004",
                "correct": True,
                "mastery_probability": 0.62,
                "confidence": 0.35,
                "misconception_ids": [],
                "synthetic": True,
            },
        )
        assert appended.status_code == 200
        assert appended.json()["version"] == 1

        events = api.get(
            "/v1/adaptive-practice/sessions/"
            "ses_m34_main_12345678/events"
        )

    assert events.status_code == 200
    assert events.json()["count"] == 1
