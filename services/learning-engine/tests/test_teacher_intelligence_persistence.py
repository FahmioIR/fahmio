import inspect
import json
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from ai_learning_twin_learning_engine.postgres_practice_persistence import (
    PostgresPracticeEvidenceRepository,
)
from ai_learning_twin_learning_engine.teacher_intelligence_persistence import (
    PersistedEvidenceContractError,
    PersistedEvidenceNotFoundError,
    PersistedEvidenceScopeError,
    build_persisted_teacher_intelligence_snapshot,
    load_session_owned_teacher_intelligence_evidence,
    verify_practice_session_owner,
)


NOW = datetime(
    2026,
    8,
    16,
    12,
    0,
    tzinfo=timezone.utc,
)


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
    event_id: str = "event-1",
    correct: bool = True,
    mastery: float = 0.72,
    confidence: float = 0.80,
    misconceptions=None,
    synthetic: bool = True,
    occurred_at=NOW,
):
    return {
        "event_id": event_id,
        "occurred_at": occurred_at.isoformat(),
        "correct": correct,
        "mastery_probability": mastery,
        "confidence": confidence,
        "misconception_ids": misconceptions or [],
        "synthetic": synthetic,
    }


def test_postgres_repository_exposes_required_session_readers():
    load_signature = inspect.signature(
        PostgresPracticeEvidenceRepository.load_session
    )

    event_signature = inspect.signature(
        PostgresPracticeEvidenceRepository.list_events
    )

    assert "session_id" in load_signature.parameters
    assert "session_id" in event_signature.parameters


def test_verify_owner_accepts_matching_persisted_session():
    repository = FakeRepository(
        sessions={
            "s1": session(),
        }
    )

    verified = verify_practice_session_owner(
        repository,
        learner_id="learner-1",
        session_id="s1",
    )

    assert verified.session_id == "s1"
    assert verified.learner_id == "learner-1"
    assert verified.skill_id == "skill-a"


def test_missing_session_fails_closed():
    repository = FakeRepository()

    with pytest.raises(
        PersistedEvidenceNotFoundError,
    ):
        verify_practice_session_owner(
            repository,
            learner_id="learner-1",
            session_id="missing",
        )


def test_cross_learner_session_is_rejected():
    repository = FakeRepository(
        sessions={
            "s1": session(
                learner_id="learner-2",
            ),
        }
    )

    with pytest.raises(
        PersistedEvidenceScopeError,
        match="outside learner scope",
    ):
        verify_practice_session_owner(
            repository,
            learner_id="learner-1",
            session_id="s1",
        )


def test_all_session_owners_are_verified_before_any_event_read():
    repository = FakeRepository(
        sessions={
            "allowed": session(
                learner_id="learner-1",
            ),
            "forbidden": session(
                learner_id="learner-2",
            ),
        },
        events={
            "allowed": [
                event(),
            ],
        },
    )

    with pytest.raises(
        PersistedEvidenceScopeError,
    ):
        load_session_owned_teacher_intelligence_evidence(
            repository,
            learner_id="learner-1",
            session_ids=[
                "allowed",
                "forbidden",
            ],
        )

    assert repository.event_calls == []


def test_mapping_event_object_uses_persisted_session_skill():
    repository = FakeRepository(
        sessions={
            "s1": session(
                skill_id="skill-from-session",
            ),
        },
        events={
            "s1": [
                SimpleNamespace(
                    event_id="e1",
                    occurred_at=NOW,
                    correct=True,
                    mastery_probability=0.75,
                    confidence=0.80,
                    misconception_ids=("m2", "m1"),
                    synthetic=True,
                )
            ],
        },
    )

    rows = (
        load_session_owned_teacher_intelligence_evidence(
            repository,
            learner_id="learner-1",
            session_ids=["s1"],
        )
    )

    assert len(rows) == 1
    assert rows[0].skill_id == "skill-from-session"
    assert rows[0].evidence_id == "practice:s1:e1"
    assert rows[0].misconception_ids == ["m1", "m2"]


def test_mapping_persisted_json_event_is_supported():
    repository = FakeRepository(
        sessions={
            "s1": session(),
        },
        events={
            "s1": [
                json.dumps(
                    event(
                        event_id="json-event",
                    )
                )
            ],
        },
    )

    rows = (
        load_session_owned_teacher_intelligence_evidence(
            repository,
            learner_id="learner-1",
            session_ids=["s1"],
        )
    )

    assert rows[0].evidence_id == (
        "practice:s1:json-event"
    )


def test_duplicate_session_ids_are_read_once():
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

    rows = (
        load_session_owned_teacher_intelligence_evidence(
            repository,
            learner_id="learner-1",
            session_ids=[
                "s1",
                "s1",
                "s1",
            ],
        )
    )

    assert len(rows) == 1
    assert repository.load_calls == ["s1"]
    assert repository.event_calls == ["s1"]


def test_multi_session_evidence_is_aggregated_deterministically():
    repository = FakeRepository(
        sessions={
            "s2": session(
                skill_id="skill-b",
            ),
            "s1": session(
                skill_id="skill-a",
            ),
        },
        events={
            "s1": [
                event(
                    event_id="e1",
                    mastery=0.40,
                ),
            ],
            "s2": [
                event(
                    event_id="e2",
                    mastery=0.85,
                ),
            ],
        },
    )

    snapshot = (
        build_persisted_teacher_intelligence_snapshot(
            repository,
            learner_id="learner-1",
            session_ids=[
                "s2",
                "s1",
            ],
            generated_at=NOW,
        )
    )

    assert snapshot.evidence_count == 2
    assert snapshot.skills_observed == 2
    assert snapshot.strongest_skill_ids[0] == "skill-b"
    assert snapshot.priority_skill_ids[0] == "skill-a"


def test_reversed_session_order_produces_same_snapshot():
    repository = FakeRepository(
        sessions={
            "s1": session(
                skill_id="skill-a",
            ),
            "s2": session(
                skill_id="skill-b",
            ),
        },
        events={
            "s1": [
                event(
                    event_id="e1",
                    mastery=0.45,
                ),
            ],
            "s2": [
                event(
                    event_id="e2",
                    mastery=0.80,
                ),
            ],
        },
    )

    first = (
        build_persisted_teacher_intelligence_snapshot(
            repository,
            learner_id="learner-1",
            session_ids=["s1", "s2"],
            generated_at=NOW,
        )
    )

    second = (
        build_persisted_teacher_intelligence_snapshot(
            repository,
            learner_id="learner-1",
            session_ids=["s2", "s1"],
            generated_at=NOW,
        )
    )

    assert first.model_dump() == second.model_dump()


def test_invalid_persisted_event_contract_is_rejected():
    repository = FakeRepository(
        sessions={
            "s1": session(),
        },
        events={
            "s1": [
                {
                    "event_id": "e1",
                    "occurred_at": NOW.isoformat(),
                    "correct": True,
                    "mastery_probability": 0.70,
                    "confidence": "not-a-number",
                    "misconception_ids": [],
                    "synthetic": True,
                }
            ],
        },
    )

    with pytest.raises(
        PersistedEvidenceContractError,
        match="confidence",
    ):
        load_session_owned_teacher_intelligence_evidence(
            repository,
            learner_id="learner-1",
            session_ids=["s1"],
        )


def test_real_persisted_evidence_stays_non_production_and_non_high_stakes():
    repository = FakeRepository(
        sessions={
            "s1": session(),
        },
        events={
            "s1": [
                event(
                    synthetic=False,
                )
            ],
        },
    )

    snapshot = (
        build_persisted_teacher_intelligence_snapshot(
            repository,
            learner_id="learner-1",
            session_ids=["s1"],
            generated_at=NOW,
        )
    )

    assert snapshot.synthetic is False
    assert snapshot.production_eligible is False
    assert snapshot.high_stakes_eligible is False
