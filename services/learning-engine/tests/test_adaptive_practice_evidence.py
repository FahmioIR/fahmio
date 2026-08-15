import json
from datetime import UTC, datetime, timedelta

import pytest

from ai_learning_twin_learning_engine.adaptive_practice import POLICY_VERSION
from ai_learning_twin_learning_engine.adaptive_practice_evidence import (
    PRACTICE_EVIDENCE_SCHEMA_VERSION,
    PRACTICE_PERSISTENCE_CONTRACT_VERSION,
    InMemoryPracticeEvidenceRepository,
    PracticeAppendCommand,
    PracticeEvidence,
    PracticePersistenceConflictError,
    build_practice_append_command,
    canonical_practice_event_json,
    new_practice_session,
    record_practice_evidence,
)


NOW = datetime(2026, 8, 15, 12, 0, tzinfo=UTC)


def session(**overrides):
    values = {
        "session_id": "ses_m31_000001",
        "learner_pseudonym": "lrn_m31_000001",
        "target_skill_id": "IR-MATH-G8-ALG-001",
        "mastery_probability": 0.55,
        "confidence": 0.45,
        "now": NOW,
    }
    values.update(overrides)
    return new_practice_session(**values)


def evidence(**overrides):
    values = {
        "event_id": "evt_m31_000001",
        "idempotency_key": "idem_m31_000001",
        "practice_item_id": "PRACTICE-ITEM-001",
        "correct": True,
        "mastery_probability": 0.68,
        "confidence": 0.55,
        "misconception_ids": (),
        "occurred_at": NOW + timedelta(minutes=1),
        "synthetic": True,
    }
    values.update(overrides)
    return PracticeEvidence(**values)


def test_session_create_is_idempotent_by_create_key():
    repo = InMemoryPracticeEvidenceRepository()
    initial = session()

    first = repo.create_session(
        initial,
        idempotency_key="create_m31_000001",
    )
    replay = repo.create_session(
        initial,
        idempotency_key="create_m31_000001",
    )

    assert first == initial
    assert replay == initial
    assert repo.load_session(initial.session_id) == initial


def test_session_create_conflicts_on_different_create_key():
    repo = InMemoryPracticeEvidenceRepository()
    initial = session()

    repo.create_session(
        initial,
        idempotency_key="create_m31_000001",
    )

    with pytest.raises(PracticePersistenceConflictError):
        repo.create_session(
            initial,
            idempotency_key="create_m31_other",
        )


def test_evidence_append_is_idempotent_and_single_event():
    repo = InMemoryPracticeEvidenceRepository()
    initial = session()
    repo.create_session(
        initial,
        idempotency_key="create_m31_000001",
    )

    item = evidence()
    first = record_practice_evidence(repo, initial, item)
    replay = record_practice_evidence(repo, initial, item)

    assert first == replay
    assert first.version == 1
    assert len(repo.list_events(initial.session_id)) == 1


def test_stale_expected_version_is_rejected_before_event_append():
    repo = InMemoryPracticeEvidenceRepository()
    initial = session()
    repo.create_session(
        initial,
        idempotency_key="create_m31_000001",
    )

    first_evidence = evidence()
    updated = record_practice_evidence(
        repo,
        initial,
        first_evidence,
    )

    stale_evidence = evidence(
        event_id="evt_m31_000002",
        idempotency_key="idem_m31_000002",
        occurred_at=NOW + timedelta(minutes=2),
    )
    stale_command = build_practice_append_command(
        initial,
        stale_evidence,
    )

    with pytest.raises(PracticePersistenceConflictError):
        repo.append_evidence_and_update_snapshot(stale_command)

    assert repo.load_session(initial.session_id) == updated
    assert len(repo.list_events(initial.session_id)) == 1


def test_event_and_snapshot_sequence_are_atomic_contract_pair():
    initial = session()
    item = evidence()

    command = build_practice_append_command(initial, item)
    payload = json.loads(command.event_json)

    assert command.expected_version == 0
    assert command.next_snapshot.version == 1
    assert payload["sequence_no"] == 1
    assert payload["session_pseudonym"] == initial.session_id
    assert payload["idempotency_key"] == item.idempotency_key


def test_incorrect_with_misconception_selects_hint_and_one_day_review():
    repo = InMemoryPracticeEvidenceRepository()
    initial = session()
    repo.create_session(initial, idempotency_key="create_m31_000001")

    item = evidence(
        correct=False,
        mastery_probability=0.42,
        confidence=0.58,
        misconception_ids=("IR-MATH-G8-MIS-001",),
    )
    updated = record_practice_evidence(repo, initial, item)

    assert updated.last_action_type == "HINT"
    assert updated.consecutive_incorrect == 1
    assert updated.consecutive_correct == 0
    assert updated.active_misconception_ids == ("IR-MATH-G8-MIS-001",)
    assert updated.next_review_due_at == item.occurred_at + timedelta(days=1)


def test_prerequisite_gap_remains_highest_priority_after_evidence():
    repo = InMemoryPracticeEvidenceRepository()
    initial = session(
        prerequisite_gaps=("IR-MATH-G8-NUM-001",),
    )
    repo.create_session(initial, idempotency_key="create_m31_000001")

    updated = record_practice_evidence(
        repo,
        initial,
        evidence(correct=False),
    )

    assert updated.last_action_type == "PREREQUISITE_REMEDIATION"


def test_two_correct_evidence_events_progress_to_harder_item():
    repo = InMemoryPracticeEvidenceRepository()
    initial = session()
    repo.create_session(initial, idempotency_key="create_m31_000001")

    first = record_practice_evidence(
        repo,
        initial,
        evidence(
            event_id="evt_m31_000001",
            idempotency_key="idem_m31_000001",
            mastery_probability=0.70,
            confidence=0.60,
        ),
    )

    second_item = evidence(
        event_id="evt_m31_000002",
        idempotency_key="idem_m31_000002",
        practice_item_id="PRACTICE-ITEM-002",
        mastery_probability=0.78,
        confidence=0.64,
        occurred_at=NOW + timedelta(minutes=2),
    )

    second = record_practice_evidence(
        repo,
        first,
        second_item,
    )

    assert second.consecutive_correct == 2
    assert second.successful_retrievals == 2
    assert second.last_action_type == "HARDER_ITEM"
    assert second.policy_version == POLICY_VERSION


def test_practice_event_is_fail_closed_and_contains_no_direct_pii():
    initial = session()
    item = evidence()

    payload = json.loads(
        canonical_practice_event_json(
            snapshot=initial,
            evidence=item,
            action_type="PARALLEL_ITEM",
            reason_code="continue_same_skill_evidence_collection",
        )
    )

    assert payload["schema_version"] == PRACTICE_EVIDENCE_SCHEMA_VERSION
    assert payload["contract_version"] == PRACTICE_PERSISTENCE_CONTRACT_VERSION
    assert payload["production_eligible"] is False
    assert payload["high_stakes_eligible"] is False
    assert payload["eligibility_reason"] == "teacher_review_pending_development_only"
    assert payload["source"] == "adaptive_practice"

    forbidden = {
        "name",
        "full_name",
        "email",
        "phone",
        "mobile",
        "address",
        "national_id",
        "student_name",
        "teacher_name",
    }
    assert forbidden.isdisjoint(payload)


def test_high_stakes_practice_evidence_is_rejected():
    initial = session()
    item = evidence(high_stakes_eligible=True)

    with pytest.raises(ValueError, match="high-stakes"):
        build_practice_append_command(initial, item)


def test_naive_evidence_timestamp_is_rejected():
    initial = session()
    item = evidence(
        occurred_at=datetime(2026, 8, 15, 12, 1),
    )

    with pytest.raises(ValueError, match="timezone-aware"):
        build_practice_append_command(initial, item)


def test_reference_repository_rejects_sequence_mismatch():
    repo = InMemoryPracticeEvidenceRepository()
    initial = session()
    repo.create_session(initial, idempotency_key="create_m31_000001")
    command = build_practice_append_command(initial, evidence())

    bad_command = PracticeAppendCommand(
        session_id=command.session_id,
        expected_version=command.expected_version,
        idempotency_key=command.idempotency_key,
        event_json=command.event_json,
        next_snapshot=command.next_snapshot.__class__(
            **{
                **command.next_snapshot.__dict__,
                "version": 3,
            }
        ),
    )

    with pytest.raises(ValueError, match="increment by one"):
        repo.append_evidence_and_update_snapshot(bad_command)


def test_reference_repository_exposes_only_opaque_pseudonyms():
    repo = InMemoryPracticeEvidenceRepository()
    initial = session()
    repo.create_session(initial, idempotency_key="create_m31_000001")
    record_practice_evidence(repo, initial, evidence())

    payload = json.loads(repo.list_events(initial.session_id)[0])
    assert payload["learner_pseudonym"].startswith("lrn_")
    assert payload["session_pseudonym"].startswith("ses_")
    assert "student_id" not in payload
