from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from ai_learning_twin_learning_engine.adaptive_practice_evidence import (
    InMemoryPracticeEvidenceRepository,
    PracticeSessionSnapshot,
)
from ai_learning_twin_learning_engine.postgres_practice_persistence import (
    PostgresPracticeAdapterSettings,
    PostgresPracticeEvidenceRepository,
)
from ai_learning_twin_learning_engine.teacher_intelligence_api import (
    configure_teacher_intelligence_persistence,
    issue_teacher_intelligence_token,
    router,
)
from ai_learning_twin_learning_engine.teacher_intelligence_persistence import (
    PersistedEvidenceNotFoundError,
    PersistedEvidenceScopeError,
    discover_practice_session_ids_for_learner,
)


SECRET = "d" * 64


def practice_snapshot(
    session_id: str,
    *,
    learner_id: str = "lrn_learner001",
    skill_id: str = "skill-a",
    updated_at: datetime | None = None,
) -> PracticeSessionSnapshot:
    return PracticeSessionSnapshot(
        session_id=session_id,
        learner_pseudonym=learner_id,
        version=0,
        status="active",
        target_skill_id=skill_id,
        mastery_probability=0.55,
        confidence=0.70,
        updated_at=updated_at or datetime.now(UTC),
    )


def event(event_id: str, *, mastery: float = 0.72, correct: bool = True):
    return {
        "event_id": event_id,
        "occurred_at": datetime.now(UTC).isoformat(),
        "correct": correct,
        "mastery_probability": mastery,
        "confidence": 0.80,
        "misconception_ids": [],
        "synthetic": True,
    }


class DiscoveryRepository:
    def __init__(self, *, discovered=None, sessions=None, events=None):
        self.discovered = list(discovered or [])
        self.sessions = sessions or {}
        self.events = events or {}
        self.discovery_calls = []
        self.load_calls = []
        self.event_calls = []

    def list_sessions_for_learner(
        self,
        learner_pseudonym: str,
        *,
        limit: int = 100,
    ):
        self.discovery_calls.append((learner_pseudonym, limit))
        return self.discovered[:limit]

    def load_session(self, session_id: str):
        self.load_calls.append(session_id)
        return self.sessions.get(session_id)

    def list_events(self, session_id: str):
        self.event_calls.append(session_id)
        return list(self.events.get(session_id, []))


class SessionOnlyRepository:
    def __init__(self):
        self.load_calls = []
        self.event_calls = []

    def load_session(self, session_id: str):
        self.load_calls.append(session_id)
        return None

    def list_events(self, session_id: str):
        self.event_calls.append(session_id)
        return []


class FakeCursor:
    def __init__(self, rows):
        self.rows = list(rows)
        self.executed = []
        self.rowcount = 0

    def execute(self, query: str, params=()):
        self.executed.append((query, params))

    def fetchone(self):
        return None

    def fetchall(self):
        return list(self.rows)


class FakeConnection:
    def __init__(self, rows):
        self.cursor_value = FakeCursor(rows)
        self.closed = 0

    def cursor(self):
        return self.cursor_value

    def commit(self):
        pass

    def rollback(self):
        pass

    def close(self):
        self.closed += 1


def postgres_row(session_id: str, learner_id: str, updated_at: datetime):
    return (
        session_id,
        learner_id,
        0,
        "active",
        "skill-a",
        0.55,
        0.70,
        "[]",
        "[]",
        0,
        0,
        0,
        None,
        None,
        "m3-adaptive-practice-0.1",
        updated_at,
    )


def token(*, learner_ids=None):
    now = datetime.now(UTC)
    return issue_teacher_intelligence_token(
        teacher_id="teacher-1",
        learner_ids=learner_ids or ["lrn_learner001"],
        issued_at=now,
        expires_at=now + timedelta(hours=1),
        secret=SECRET,
    )


def build_client(monkeypatch, *, repository, enabled: bool = True):
    if enabled:
        monkeypatch.setenv("ALT_TEACHER_INTELLIGENCE_ENABLED", "true")
    else:
        monkeypatch.delenv(
            "ALT_TEACHER_INTELLIGENCE_ENABLED",
            raising=False,
        )

    monkeypatch.setenv(
        "ALT_TEACHER_INTELLIGENCE_AUTH_SECRET",
        SECRET,
    )
    configure_teacher_intelligence_persistence(repository)
    app = FastAPI()
    app.include_router(router)
    return TestClient(app)


def auth_header(value: str):
    return {"Authorization": f"Bearer {value}"}


@pytest.fixture(autouse=True)
def reset_repository():
    configure_teacher_intelligence_persistence(None)
    yield
    configure_teacher_intelligence_persistence(None)


def test_in_memory_discovery_filters_orders_and_limits():
    repository = InMemoryPracticeEvidenceRepository()
    old = datetime(2026, 8, 15, tzinfo=UTC)
    new = datetime(2026, 8, 16, tzinfo=UTC)

    for snapshot in (
        practice_snapshot("ses_old00001", updated_at=old),
        practice_snapshot("ses_new00002", updated_at=new),
        practice_snapshot(
            "ses_other001",
            learner_id="lrn_other0001",
            updated_at=new,
        ),
    ):
        repository.create_session(
            snapshot,
            idempotency_key="create-" + snapshot.session_id,
        )

    discovered = repository.list_sessions_for_learner(
        "lrn_learner001",
        limit=1,
    )
    assert [item.session_id for item in discovered] == ["ses_new00002"]


def test_in_memory_discovery_rejects_blank_owner():
    repository = InMemoryPracticeEvidenceRepository()
    with pytest.raises(ValueError, match="learner_pseudonym"):
        repository.list_sessions_for_learner("  ")


def test_postgres_discovery_uses_owner_predicate_order_and_limit():
    now = datetime.now(UTC)
    connection = FakeConnection(
        [postgres_row("ses_new00002", "lrn_learner001", now)]
    )
    repository = PostgresPracticeEvidenceRepository(
        connection_factory=lambda: connection,
        settings=PostgresPracticeAdapterSettings(retention_days=30),
    )

    discovered = repository.list_sessions_for_learner(
        "lrn_learner001",
        limit=25,
    )
    assert [item.session_id for item in discovered] == ["ses_new00002"]

    sql = "\n".join(
        query for query, _ in connection.cursor_value.executed
    )
    assert "WHERE learner_pseudonym = %s" in sql
    assert "ORDER BY updated_at DESC, session_id ASC" in sql
    assert "LIMIT %s" in sql
    assert connection.cursor_value.executed[-1][1] == (
        "lrn_learner001",
        25,
    )


def test_postgres_blank_owner_fails_before_connection():
    calls = []

    def connection_factory():
        calls.append(True)
        raise AssertionError("connection should not be opened")

    repository = PostgresPracticeEvidenceRepository(
        connection_factory=connection_factory,
        settings=PostgresPracticeAdapterSettings(retention_days=30),
    )

    with pytest.raises(ValueError, match="learner_pseudonym"):
        repository.list_sessions_for_learner("")

    assert calls == []


def test_discovery_helper_rejects_empty_result():
    repository = DiscoveryRepository()
    with pytest.raises(PersistedEvidenceNotFoundError):
        discover_practice_session_ids_for_learner(
            repository,
            learner_id="lrn_learner001",
        )


def test_discovery_helper_rejects_cross_learner_result():
    repository = DiscoveryRepository(
        discovered=[
            practice_snapshot(
                "ses_other001",
                learner_id="lrn_other0001",
            )
        ]
    )

    with pytest.raises(PersistedEvidenceScopeError):
        discover_practice_session_ids_for_learner(
            repository,
            learner_id="lrn_learner001",
        )

    assert repository.load_calls == []
    assert repository.event_calls == []


def test_discovered_endpoint_disabled_before_discovery(monkeypatch):
    repository = DiscoveryRepository()
    client = build_client(
        monkeypatch,
        repository=repository,
        enabled=False,
    )
    response = client.post(
        "/v1/teacher-intelligence/discovered-persisted-snapshot",
        json={"learner_id": "lrn_learner001"},
    )
    assert response.status_code == 404
    assert repository.discovery_calls == []


def test_discovered_endpoint_missing_bearer_before_discovery(monkeypatch):
    repository = DiscoveryRepository()
    client = build_client(monkeypatch, repository=repository)
    response = client.post(
        "/v1/teacher-intelligence/discovered-persisted-snapshot",
        json={"learner_id": "lrn_learner001"},
    )
    assert response.status_code == 401
    assert repository.discovery_calls == []


def test_discovered_endpoint_invalid_bearer_before_discovery(monkeypatch):
    repository = DiscoveryRepository()
    client = build_client(monkeypatch, repository=repository)
    response = client.post(
        "/v1/teacher-intelligence/discovered-persisted-snapshot",
        json={"learner_id": "lrn_learner001"},
        headers=auth_header("not-a-valid-token"),
    )
    assert response.status_code == 401
    assert repository.discovery_calls == []


def test_discovered_endpoint_scope_check_before_discovery(monkeypatch):
    repository = DiscoveryRepository()
    client = build_client(monkeypatch, repository=repository)
    response = client.post(
        "/v1/teacher-intelligence/discovered-persisted-snapshot",
        json={"learner_id": "lrn_other0001"},
        headers=auth_header(
            token(learner_ids=["lrn_learner001"])
        ),
    )
    assert response.status_code == 403
    assert repository.discovery_calls == []


def test_discovered_endpoint_requires_discovery_capability(monkeypatch):
    repository = SessionOnlyRepository()
    client = build_client(monkeypatch, repository=repository)
    response = client.post(
        "/v1/teacher-intelligence/discovered-persisted-snapshot",
        json={"learner_id": "lrn_learner001"},
        headers=auth_header(token()),
    )
    assert response.status_code == 503
    assert repository.load_calls == []
    assert repository.event_calls == []


def test_discovered_endpoint_no_sessions_returns_404(monkeypatch):
    repository = DiscoveryRepository()
    client = build_client(monkeypatch, repository=repository)
    response = client.post(
        "/v1/teacher-intelligence/discovered-persisted-snapshot",
        json={
            "learner_id": "lrn_learner001",
            "session_limit": 20,
        },
        headers=auth_header(token()),
    )
    assert response.status_code == 404
    assert repository.discovery_calls == [
        ("lrn_learner001", 20)
    ]


def test_discovered_endpoint_builds_snapshot_from_scoped_sessions(
    monkeypatch,
):
    snapshot = practice_snapshot("ses_owned001")
    repository = DiscoveryRepository(
        discovered=[snapshot],
        sessions={snapshot.session_id: snapshot},
        events={snapshot.session_id: [event("event-1")]},
    )
    client = build_client(monkeypatch, repository=repository)
    response = client.post(
        "/v1/teacher-intelligence/discovered-persisted-snapshot",
        json={
            "learner_id": "lrn_learner001",
            "session_limit": 10,
        },
        headers=auth_header(token()),
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["teacher_id"] == "teacher-1"
    assert payload["learner_id"] == "lrn_learner001"
    assert payload["scope_verified"] is True
    assert payload["snapshot"]["evidence_count"] == 1
    assert repository.discovery_calls == [
        ("lrn_learner001", 10)
    ]
    assert repository.load_calls == ["ses_owned001"]
    assert repository.event_calls == ["ses_owned001"]


def test_existing_caller_supplied_persisted_endpoint_is_preserved(
    monkeypatch,
):
    snapshot = practice_snapshot("ses_owned001")
    repository = DiscoveryRepository(
        discovered=[snapshot],
        sessions={snapshot.session_id: snapshot},
        events={snapshot.session_id: [event("event-1")]},
    )
    client = build_client(monkeypatch, repository=repository)
    response = client.post(
        "/v1/teacher-intelligence/persisted-snapshot",
        json={
            "learner_id": "lrn_learner001",
            "session_ids": ["ses_owned001"],
        },
        headers=auth_header(token()),
    )

    assert response.status_code == 200
    assert repository.discovery_calls == []
    assert repository.load_calls == ["ses_owned001"]
    assert repository.event_calls == ["ses_owned001"]
