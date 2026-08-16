from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from ai_learning_twin_learning_engine.teacher_intelligence_api import (
    configure_teacher_intelligence_persistence,
    issue_teacher_intelligence_token,
    router,
)


SECRET = "s" * 64


class FakeRepository:
    def __init__(
        self,
        *,
        sessions=None,
        events=None,
    ):
        self.sessions = sessions or {}
        self.events = events or {}
        self.load_calls = []
        self.event_calls = []

    def load_session(
        self,
        session_id: str,
    ):
        self.load_calls.append(
            session_id
        )

        return self.sessions.get(
            session_id
        )

    def list_events(
        self,
        session_id: str,
    ):
        self.event_calls.append(
            session_id
        )

        return list(
            self.events.get(
                session_id,
                [],
            )
        )


def session(
    *,
    learner_id: str = "learner-1",
    skill_id: str = "skill-a",
):
    return SimpleNamespace(
        learner_pseudonym=learner_id,
        target_skill_id=skill_id,
    )


def event(
    *,
    event_id: str = "e1",
    mastery: float = 0.72,
    correct: bool = True,
    synthetic: bool = True,
):
    return {
        "event_id": event_id,
        "occurred_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "correct": correct,
        "mastery_probability": mastery,
        "confidence": 0.80,
        "misconception_ids": [],
        "synthetic": synthetic,
    }


def token(
    *,
    learner_ids=None,
    secret: str = SECRET,
):
    now = datetime.now(
        timezone.utc
    )

    return issue_teacher_intelligence_token(
        teacher_id="teacher-1",
        learner_ids=(
            learner_ids
            or ["learner-1"]
        ),
        issued_at=now,
        expires_at=(
            now + timedelta(hours=1)
        ),
        secret=secret,
    )


def build_client(
    monkeypatch,
    *,
    enabled: bool = True,
    secret: str | None = SECRET,
    repository=None,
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

    configure_teacher_intelligence_persistence(
        repository
    )

    app = FastAPI()
    app.include_router(router)

    return TestClient(app)


def body(
    *,
    learner_id: str = "learner-1",
    session_ids=None,
):
    return {
        "learner_id": learner_id,
        "session_ids": (
            session_ids
            or ["s1"]
        ),
    }


def auth_header(
    issued_token: str,
):
    return {
        "Authorization": (
            f"Bearer {issued_token}"
        )
    }


@pytest.fixture(autouse=True)
def reset_persistence_binding():
    configure_teacher_intelligence_persistence(
        None
    )

    yield

    configure_teacher_intelligence_persistence(
        None
    )


def test_persisted_endpoint_disabled_by_default(
    monkeypatch,
):
    repository = FakeRepository()

    client = build_client(
        monkeypatch,
        enabled=False,
        repository=repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/persisted-snapshot",
        json=body(),
    )

    assert response.status_code == 404
    assert repository.load_calls == []


def test_enabled_without_teacher_secret_fails_closed(
    monkeypatch,
):
    repository = FakeRepository()

    client = build_client(
        monkeypatch,
        secret=None,
        repository=repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/persisted-snapshot",
        json=body(),
    )

    assert response.status_code == 503
    assert repository.load_calls == []


def test_missing_bearer_is_rejected_before_persistence(
    monkeypatch,
):
    repository = FakeRepository()

    client = build_client(
        monkeypatch,
        repository=repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/persisted-snapshot",
        json=body(),
    )

    assert response.status_code == 401
    assert repository.load_calls == []


def test_invalid_bearer_is_rejected_before_persistence(
    monkeypatch,
):
    repository = FakeRepository()

    client = build_client(
        monkeypatch,
        repository=repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/persisted-snapshot",
        json=body(),
        headers=auth_header(
            "not-a-token"
        ),
    )

    assert response.status_code == 401
    assert repository.load_calls == []


def test_teacher_claim_scope_is_checked_before_persistence(
    monkeypatch,
):
    repository = FakeRepository()

    client = build_client(
        monkeypatch,
        repository=repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/persisted-snapshot",
        json=body(
            learner_id="learner-2",
        ),
        headers=auth_header(
            token(
                learner_ids=[
                    "learner-1"
                ]
            )
        ),
    )

    assert response.status_code == 403
    assert repository.load_calls == []


def test_missing_runtime_repository_fails_closed(
    monkeypatch,
):
    client = build_client(
        monkeypatch,
        repository=None,
    )

    response = client.post(
        "/v1/teacher-intelligence/persisted-snapshot",
        json=body(),
        headers=auth_header(
            token()
        ),
    )

    assert response.status_code == 503

    assert (
        response.json()["detail"]["code"]
        == "teacher_intelligence_persistence_not_configured"
    )


def test_missing_persisted_session_returns_404(
    monkeypatch,
):
    repository = FakeRepository()

    client = build_client(
        monkeypatch,
        repository=repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/persisted-snapshot",
        json=body(),
        headers=auth_header(
            token()
        ),
    )

    assert response.status_code == 404

    assert (
        response.json()["detail"]["code"]
        == "teacher_intelligence_persisted_session_not_found"
    )


def test_cross_learner_session_returns_403_without_event_read(
    monkeypatch,
):
    repository = FakeRepository(
        sessions={
            "s1": session(
                learner_id="learner-2"
            )
        },
        events={
            "s1": [
                event()
            ]
        },
    )

    client = build_client(
        monkeypatch,
        repository=repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/persisted-snapshot",
        json=body(),
        headers=auth_header(
            token()
        ),
    )

    assert response.status_code == 403
    assert repository.event_calls == []


def test_valid_persisted_session_returns_teacher_snapshot(
    monkeypatch,
):
    repository = FakeRepository(
        sessions={
            "s1": session(),
        },
        events={
            "s1": [
                event(),
            ],
        },
    )

    client = build_client(
        monkeypatch,
        repository=repository,
    )

    issued_token = token()

    response = client.post(
        "/v1/teacher-intelligence/persisted-snapshot",
        json=body(),
        headers=auth_header(
            issued_token
        ),
    )

    assert response.status_code == 200

    payload = response.json()

    assert payload["teacher_id"] == "teacher-1"
    assert payload["learner_id"] == "learner-1"
    assert payload["scope_verified"] is True
    assert payload["snapshot"]["evidence_count"] == 1


def test_multiple_verified_sessions_are_aggregated(
    monkeypatch,
):
    repository = FakeRepository(
        sessions={
            "s1": session(
                skill_id="skill-a"
            ),
            "s2": session(
                skill_id="skill-b"
            ),
        },
        events={
            "s1": [
                event(
                    event_id="e1",
                    mastery=0.40,
                )
            ],
            "s2": [
                event(
                    event_id="e2",
                    mastery=0.85,
                )
            ],
        },
    )

    client = build_client(
        monkeypatch,
        repository=repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/persisted-snapshot",
        json=body(
            session_ids=[
                "s2",
                "s1",
            ]
        ),
        headers=auth_header(
            token()
        ),
    )

    assert response.status_code == 200

    snapshot = response.json()["snapshot"]

    assert snapshot["evidence_count"] == 2
    assert snapshot["skills_observed"] == 2
    assert snapshot["strongest_skill_ids"][0] == "skill-b"
    assert snapshot["priority_skill_ids"][0] == "skill-a"


def test_invalid_persisted_evidence_returns_controlled_500(
    monkeypatch,
):
    repository = FakeRepository(
        sessions={
            "s1": session(),
        },
        events={
            "s1": [
                {
                    **event(),
                    "confidence": "invalid",
                }
            ],
        },
    )

    client = build_client(
        monkeypatch,
        repository=repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/persisted-snapshot",
        json=body(),
        headers=auth_header(
            token()
        ),
    )

    assert response.status_code == 500

    assert (
        response.json()["detail"]["code"]
        == "teacher_intelligence_persisted_evidence_invalid"
    )


def test_success_response_never_echoes_secret_or_token(
    monkeypatch,
):
    repository = FakeRepository(
        sessions={
            "s1": session(),
        },
        events={
            "s1": [
                event(),
            ],
        },
    )

    client = build_client(
        monkeypatch,
        repository=repository,
    )

    issued_token = token()

    response = client.post(
        "/v1/teacher-intelligence/persisted-snapshot",
        json=body(),
        headers=auth_header(
            issued_token
        ),
    )

    assert response.status_code == 200
    assert SECRET not in response.text
    assert issued_token not in response.text
