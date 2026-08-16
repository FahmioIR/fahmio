from datetime import datetime, timedelta, timezone

from fastapi import FastAPI
from fastapi.testclient import TestClient

from ai_learning_twin_learning_engine.teacher_intelligence_api import (
    issue_teacher_intelligence_token,
    router,
)


SECRET = "s" * 64
OTHER_SECRET = "x" * 64
NOW = datetime.now(timezone.utc)


def build_client(
    monkeypatch,
    *,
    enabled: bool = True,
    secret: str | None = SECRET,
) -> TestClient:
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

    if secret is None:
        monkeypatch.delenv(
            "ALT_TEACHER_INTELLIGENCE_AUTH_SECRET",
            raising=False,
        )
    else:
        monkeypatch.setenv(
            "ALT_TEACHER_INTELLIGENCE_AUTH_SECRET",
            secret,
        )

    app = FastAPI()
    app.include_router(router)

    return TestClient(app)


def token(
    *,
    secret: str = SECRET,
    learner_ids: list[str] | None = None,
    expires_delta: timedelta = timedelta(hours=1),
) -> str:
    return issue_teacher_intelligence_token(
        teacher_id="teacher-1",
        learner_ids=learner_ids or ["learner-1"],
        issued_at=NOW,
        expires_at=NOW + expires_delta,
        secret=secret,
    )


def request_body(
    *,
    learner_id: str = "learner-1",
    evidence_learner_id: str | None = None,
    synthetic: bool = True,
) -> dict:
    evidence_learner_id = (
        evidence_learner_id
        if evidence_learner_id is not None
        else learner_id
    )

    return {
        "learner_id": learner_id,
        "generated_at": NOW.isoformat(),
        "evidence": [
            {
                "evidence_id": "e1",
                "learner_id": evidence_learner_id,
                "skill_id": "skill-a",
                "observed_at": NOW.isoformat(),
                "correct": True,
                "mastery_probability": 0.72,
                "confidence": 0.80,
                "misconception_ids": [],
                "synthetic": synthetic,
            }
        ],
    }


def auth_header(value: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {value}",
    }


def test_disabled_by_default_returns_404(monkeypatch):
    client = build_client(
        monkeypatch,
        enabled=False,
    )

    response = client.post(
        "/v1/teacher-intelligence/snapshot",
        json=request_body(),
    )

    assert response.status_code == 404
    assert response.json()["detail"]["code"] == (
        "teacher_intelligence_disabled"
    )


def test_enabled_without_secret_fails_closed(monkeypatch):
    client = build_client(
        monkeypatch,
        secret=None,
    )

    response = client.post(
        "/v1/teacher-intelligence/snapshot",
        json=request_body(),
    )

    assert response.status_code == 503
    assert response.json()["detail"]["code"] == (
        "teacher_intelligence_auth_not_configured"
    )


def test_missing_bearer_returns_401(monkeypatch):
    client = build_client(monkeypatch)

    response = client.post(
        "/v1/teacher-intelligence/snapshot",
        json=request_body(),
    )

    assert response.status_code == 401
    assert response.json()["detail"]["code"] == (
        "teacher_intelligence_auth_required"
    )


def test_malformed_token_returns_401(monkeypatch):
    client = build_client(monkeypatch)

    response = client.post(
        "/v1/teacher-intelligence/snapshot",
        json=request_body(),
        headers=auth_header("not-a-token"),
    )

    assert response.status_code == 401
    assert response.json()["detail"]["code"] == (
        "teacher_intelligence_auth_invalid"
    )


def test_wrong_signature_returns_401(monkeypatch):
    client = build_client(monkeypatch)

    response = client.post(
        "/v1/teacher-intelligence/snapshot",
        json=request_body(),
        headers=auth_header(
            token(secret=OTHER_SECRET)
        ),
    )

    assert response.status_code == 401
    assert response.json()["detail"]["code"] == (
        "teacher_intelligence_auth_invalid"
    )


def test_expired_token_returns_401(monkeypatch):
    client = build_client(monkeypatch)

    expired = issue_teacher_intelligence_token(
        teacher_id="teacher-1",
        learner_ids=["learner-1"],
        issued_at=NOW - timedelta(hours=2),
        expires_at=NOW - timedelta(hours=1),
        secret=SECRET,
    )

    response = client.post(
        "/v1/teacher-intelligence/snapshot",
        json=request_body(),
        headers=auth_header(expired),
    )

    assert response.status_code == 401
    assert response.json()["detail"]["code"] == (
        "teacher_intelligence_auth_invalid"
    )


def test_out_of_scope_learner_returns_403(monkeypatch):
    client = build_client(monkeypatch)

    response = client.post(
        "/v1/teacher-intelligence/snapshot",
        json=request_body(
            learner_id="learner-2"
        ),
        headers=auth_header(
            token(
                learner_ids=["learner-1"]
            )
        ),
    )

    assert response.status_code == 403
    assert response.json()["detail"]["code"] == (
        "teacher_intelligence_learner_out_of_scope"
    )


def test_scoped_teacher_receives_snapshot(monkeypatch):
    client = build_client(monkeypatch)

    response = client.post(
        "/v1/teacher-intelligence/snapshot",
        json=request_body(),
        headers=auth_header(token()),
    )

    assert response.status_code == 200

    payload = response.json()

    assert payload["teacher_id"] == "teacher-1"
    assert payload["learner_id"] == "learner-1"
    assert payload["scope_verified"] is True
    assert payload["snapshot"]["evidence_count"] == 1


def test_payload_learner_mismatch_returns_422(monkeypatch):
    client = build_client(monkeypatch)

    response = client.post(
        "/v1/teacher-intelligence/snapshot",
        json=request_body(
            evidence_learner_id="learner-2"
        ),
        headers=auth_header(token()),
    )

    assert response.status_code == 422
    assert response.json()["detail"]["code"] == (
        "teacher_intelligence_evidence_learner_mismatch"
    )


def test_real_evidence_still_not_production_eligible(monkeypatch):
    client = build_client(monkeypatch)

    response = client.post(
        "/v1/teacher-intelligence/snapshot",
        json=request_body(
            synthetic=False
        ),
        headers=auth_header(token()),
    )

    assert response.status_code == 200

    snapshot = response.json()["snapshot"]

    assert snapshot["synthetic"] is False
    assert snapshot["production_eligible"] is False
    assert snapshot["high_stakes_eligible"] is False


def test_response_does_not_echo_secret_or_token(monkeypatch):
    client = build_client(monkeypatch)
    issued_token = token()

    response = client.post(
        "/v1/teacher-intelligence/snapshot",
        json=request_body(),
        headers=auth_header(issued_token),
    )

    assert response.status_code == 200

    body = response.text

    assert SECRET not in body
    assert issued_token not in body


def test_main_app_registers_teacher_intelligence_route():
    from ai_learning_twin_learning_engine.main import app

    schema = app.openapi()

    assert (
        "/v1/teacher-intelligence/snapshot"
        in schema["paths"]
    )
