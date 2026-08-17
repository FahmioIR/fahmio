from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from ai_learning_twin_learning_engine.adaptive_practice_evidence import (
    PracticeSessionSnapshot,
)
from ai_learning_twin_learning_engine.teacher_intelligence_api import (
    MAX_TEACHER_CAPABILITY_LEARNERS,
    MAX_TEACHER_OVERVIEW_LEARNERS,
    MAX_TEACHER_OVERVIEW_SESSION_LIMIT,
    configure_teacher_intelligence_persistence,
    issue_teacher_intelligence_token,
    router,
)


SECRET = "m" * 64


def practice_snapshot(
    session_id: str,
    *,
    learner_id: str,
) -> PracticeSessionSnapshot:
    return PracticeSessionSnapshot(
        session_id=session_id,
        learner_pseudonym=learner_id,
        version=0,
        status="active",
        target_skill_id="skill-a",
        mastery_probability=0.55,
        confidence=0.70,
        updated_at=datetime.now(UTC),
    )


def evidence_event(
    event_id: str,
):
    return {
        "event_id": event_id,
        "occurred_at": datetime.now(
            UTC
        ).isoformat(),
        "correct": True,
        "mastery_probability": 0.72,
        "confidence": 0.80,
        "misconception_ids": [],
        "synthetic": True,
    }


class MultiLearnerRepository:
    def __init__(
        self,
        *,
        sessions=None,
        events=None,
        cross_owner_learner=None,
    ):
        self.sessions = sessions or {}
        self.events = events or {}
        self.cross_owner_learner = (
            cross_owner_learner
        )
        self.discovery_calls = []
        self.load_calls = []
        self.event_calls = []

    def list_sessions_for_learner(
        self,
        learner_pseudonym: str,
        *,
        limit: int = 100,
    ):
        self.discovery_calls.append(
            (
                learner_pseudonym,
                limit,
            )
        )

        if (
            self.cross_owner_learner
            == learner_pseudonym
        ):
            return [
                practice_snapshot(
                    "ses_cross0001",
                    learner_id="lrn_wrong0001",
                )
            ]

        return [
            snapshot
            for snapshot in self.sessions.values()
            if snapshot.learner_pseudonym
            == learner_pseudonym
        ][:limit]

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


class SessionOnlyRepository:
    def __init__(self):
        self.load_calls = []
        self.event_calls = []

    def load_session(
        self,
        session_id: str,
    ):
        self.load_calls.append(
            session_id
        )
        return None

    def list_events(
        self,
        session_id: str,
    ):
        self.event_calls.append(
            session_id
        )
        return []


def token(
    learner_ids,
):
    now = datetime.now(UTC)

    return issue_teacher_intelligence_token(
        teacher_id="teacher-1",
        learner_ids=learner_ids,
        issued_at=now,
        expires_at=(
            now + timedelta(hours=1)
        ),
        secret=SECRET,
    )


def auth_header(value: str):
    return {
        "Authorization": (
            f"Bearer {value}"
        )
    }


def build_client(
    monkeypatch,
    repository,
    *,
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

    configure_teacher_intelligence_persistence(
        repository
    )

    app = FastAPI()
    app.include_router(router)

    return TestClient(app)


@pytest.fixture(autouse=True)
def reset_repository():
    configure_teacher_intelligence_persistence(
        None
    )

    yield

    configure_teacher_intelligence_persistence(
        None
    )


def test_boundary_constants_are_explicit():
    assert MAX_TEACHER_CAPABILITY_LEARNERS == 100
    assert MAX_TEACHER_OVERVIEW_LEARNERS == 10
    assert MAX_TEACHER_OVERVIEW_SESSION_LIMIT == 25


def test_teacher_capability_rejects_more_than_100_learners():
    learner_ids = [
        f"lrn_{index:04d}"
        for index in range(
            MAX_TEACHER_CAPABILITY_LEARNERS
            + 1
        )
    ]

    with pytest.raises(ValueError):
        token(learner_ids)


def test_disabled_before_any_discovery(
    monkeypatch,
):
    repository = MultiLearnerRepository()
    client = build_client(
        monkeypatch,
        repository,
        enabled=False,
    )

    response = client.post(
        "/v1/teacher-intelligence/discovered-overview",
        json={
            "learner_ids": ["lrn_a"]
        },
    )

    assert response.status_code == 404
    assert repository.discovery_calls == []


def test_missing_bearer_before_any_discovery(
    monkeypatch,
):
    repository = MultiLearnerRepository()
    client = build_client(
        monkeypatch,
        repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/discovered-overview",
        json={
            "learner_ids": ["lrn_a"]
        },
    )

    assert response.status_code == 401
    assert repository.discovery_calls == []


def test_invalid_bearer_before_any_discovery(
    monkeypatch,
):
    repository = MultiLearnerRepository()
    client = build_client(
        monkeypatch,
        repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/discovered-overview",
        json={
            "learner_ids": ["lrn_a"]
        },
        headers=auth_header(
            "invalid"
        ),
    )

    assert response.status_code == 401
    assert repository.discovery_calls == []


def test_any_out_of_scope_learner_blocks_entire_batch_before_discovery(
    monkeypatch,
):
    repository = MultiLearnerRepository()
    client = build_client(
        monkeypatch,
        repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/discovered-overview",
        json={
            "learner_ids": [
                "lrn_a",
                "lrn_out",
            ]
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
    assert repository.discovery_calls == []
    assert repository.load_calls == []
    assert repository.event_calls == []


def test_more_than_10_requested_learners_is_422_before_discovery(
    monkeypatch,
):
    repository = MultiLearnerRepository()

    learner_ids = [
        f"lrn_{index:02d}"
        for index in range(
            MAX_TEACHER_OVERVIEW_LEARNERS
            + 1
        )
    ]

    client = build_client(
        monkeypatch,
        repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/discovered-overview",
        json={
            "learner_ids": learner_ids,
        },
        headers=auth_header(
            token(learner_ids)
        ),
    )

    assert response.status_code == 422
    assert repository.discovery_calls == []


def test_duplicate_requested_learners_is_422_before_discovery(
    monkeypatch,
):
    repository = MultiLearnerRepository()
    client = build_client(
        monkeypatch,
        repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/discovered-overview",
        json={
            "learner_ids": [
                "lrn_a",
                "lrn_a",
            ]
        },
        headers=auth_header(
            token(["lrn_a"])
        ),
    )

    assert response.status_code == 422
    assert repository.discovery_calls == []


def test_blank_requested_learner_is_422_before_discovery(
    monkeypatch,
):
    repository = MultiLearnerRepository()
    client = build_client(
        monkeypatch,
        repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/discovered-overview",
        json={
            "learner_ids": [
                "lrn_a",
                "   ",
            ]
        },
        headers=auth_header(
            token(["lrn_a"])
        ),
    )

    assert response.status_code == 422
    assert repository.discovery_calls == []


def test_session_limit_above_25_is_422_before_discovery(
    monkeypatch,
):
    repository = MultiLearnerRepository()
    client = build_client(
        monkeypatch,
        repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/discovered-overview",
        json={
            "learner_ids": ["lrn_a"],
            "session_limit": (
                MAX_TEACHER_OVERVIEW_SESSION_LIMIT
                + 1
            ),
        },
        headers=auth_header(
            token(["lrn_a"])
        ),
    )

    assert response.status_code == 422
    assert repository.discovery_calls == []


def test_missing_repository_returns_503(
    monkeypatch,
):
    monkeypatch.setenv(
        "ALT_TEACHER_INTELLIGENCE_ENABLED",
        "true",
    )
    monkeypatch.setenv(
        "ALT_TEACHER_INTELLIGENCE_AUTH_SECRET",
        SECRET,
    )

    configure_teacher_intelligence_persistence(
        None
    )

    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    response = client.post(
        "/v1/teacher-intelligence/discovered-overview",
        json={
            "learner_ids": ["lrn_a"]
        },
        headers=auth_header(
            token(["lrn_a"])
        ),
    )

    assert response.status_code == 503


def test_repository_without_discovery_capability_returns_503(
    monkeypatch,
):
    repository = SessionOnlyRepository()
    client = build_client(
        monkeypatch,
        repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/discovered-overview",
        json={
            "learner_ids": ["lrn_a"]
        },
        headers=auth_header(
            token(["lrn_a"])
        ),
    )

    assert response.status_code == 503
    assert repository.load_calls == []
    assert repository.event_calls == []


def test_no_sessions_is_item_level_no_evidence_not_batch_failure(
    monkeypatch,
):
    repository = MultiLearnerRepository()
    client = build_client(
        monkeypatch,
        repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/discovered-overview",
        json={
            "learner_ids": [
                "lrn_a",
                "lrn_b",
            ],
            "session_limit": 5,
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

    assert payload["requested_count"] == 2
    assert payload["snapshot_count"] == 0
    assert payload["no_evidence_count"] == 2
    assert [
        item["status"]
        for item in payload["items"]
    ] == [
        "no_persisted_sessions",
        "no_persisted_sessions",
    ]

    assert repository.discovery_calls == [
        ("lrn_a", 5),
        ("lrn_b", 5),
    ]


def test_two_scoped_learners_return_two_snapshots_in_request_order(
    monkeypatch,
):
    session_a = practice_snapshot(
        "ses_a",
        learner_id="lrn_a",
    )
    session_b = practice_snapshot(
        "ses_b",
        learner_id="lrn_b",
    )

    repository = MultiLearnerRepository(
        sessions={
            "ses_a": session_a,
            "ses_b": session_b,
        },
        events={
            "ses_a": [
                evidence_event(
                    "event-a"
                )
            ],
            "ses_b": [
                evidence_event(
                    "event-b"
                )
            ],
        },
    )

    client = build_client(
        monkeypatch,
        repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/discovered-overview",
        json={
            "learner_ids": [
                "lrn_b",
                "lrn_a",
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
    assert payload["snapshot_count"] == 2
    assert payload["no_evidence_count"] == 0
    assert [
        item["learner_id"]
        for item in payload["items"]
    ] == [
        "lrn_b",
        "lrn_a",
    ]


def test_mixed_ready_and_no_evidence_counts_are_deterministic(
    monkeypatch,
):
    session_a = practice_snapshot(
        "ses_a",
        learner_id="lrn_a",
    )

    repository = MultiLearnerRepository(
        sessions={
            "ses_a": session_a,
        },
        events={
            "ses_a": [
                evidence_event(
                    "event-a"
                )
            ]
        },
    )

    client = build_client(
        monkeypatch,
        repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/discovered-overview",
        json={
            "learner_ids": [
                "lrn_a",
                "lrn_b",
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

    assert response.status_code == 200

    payload = response.json()

    assert payload["snapshot_count"] == 1
    assert payload["no_evidence_count"] == 1
    assert [
        item["status"]
        for item in payload["items"]
    ] == [
        "ready",
        "no_persisted_sessions",
    ]


def test_cross_owner_discovery_invariant_is_controlled_500(
    monkeypatch,
):
    repository = MultiLearnerRepository(
        cross_owner_learner="lrn_a"
    )

    client = build_client(
        monkeypatch,
        repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/discovered-overview",
        json={
            "learner_ids": ["lrn_a"]
        },
        headers=auth_header(
            token(["lrn_a"])
        ),
    )

    assert response.status_code == 500
    assert repository.load_calls == []
    assert repository.event_calls == []


def test_existing_discovered_persisted_snapshot_endpoint_is_preserved(
    monkeypatch,
):
    session_a = practice_snapshot(
        "ses_a",
        learner_id="lrn_a",
    )

    repository = MultiLearnerRepository(
        sessions={
            "ses_a": session_a,
        },
        events={
            "ses_a": [
                evidence_event(
                    "event-a"
                )
            ]
        },
    )

    client = build_client(
        monkeypatch,
        repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/discovered-persisted-snapshot",
        json={
            "learner_id": "lrn_a",
            "session_limit": 10,
        },
        headers=auth_header(
            token(["lrn_a"])
        ),
    )

    assert response.status_code == 200


def test_existing_caller_supplied_persisted_snapshot_endpoint_is_preserved(
    monkeypatch,
):
    session_a = practice_snapshot(
        "ses_a",
        learner_id="lrn_a",
    )

    repository = MultiLearnerRepository(
        sessions={
            "ses_a": session_a,
        },
        events={
            "ses_a": [
                evidence_event(
                    "event-a"
                )
            ]
        },
    )

    client = build_client(
        monkeypatch,
        repository,
    )

    response = client.post(
        "/v1/teacher-intelligence/persisted-snapshot",
        json={
            "learner_id": "lrn_a",
            "session_ids": ["ses_a"],
        },
        headers=auth_header(
            token(["lrn_a"])
        ),
    )

    assert response.status_code == 200
    assert repository.discovery_calls == []
