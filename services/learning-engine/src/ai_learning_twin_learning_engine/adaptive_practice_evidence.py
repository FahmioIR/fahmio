from __future__ import annotations

import json
from dataclasses import asdict, dataclass, replace
from datetime import UTC, datetime
from typing import Literal, Protocol

from ai_learning_twin_learning_engine.adaptive_practice import (
    POLICY_VERSION,
    PracticeState,
    next_spaced_review_at,
    select_next_learning_action,
)


PRACTICE_PERSISTENCE_CONTRACT_VERSION = "m3-practice-persistence-0.1"
PRACTICE_EVIDENCE_SCHEMA_VERSION = "m3-practice-evidence-0.1"

PracticeStatus = Literal["active", "completed"]


class PracticePersistenceConflictError(RuntimeError):
    """Raised when optimistic concurrency detects a stale practice snapshot."""


@dataclass(frozen=True)
class PracticeSessionSnapshot:
    session_id: str
    learner_pseudonym: str
    version: int
    status: PracticeStatus
    target_skill_id: str
    mastery_probability: float
    confidence: float
    prerequisite_gaps: tuple[str, ...] = ()
    active_misconception_ids: tuple[str, ...] = ()
    consecutive_incorrect: int = 0
    consecutive_correct: int = 0
    successful_retrievals: int = 0
    next_review_due_at: datetime | None = None
    last_action_type: str | None = None
    policy_version: str = POLICY_VERSION
    updated_at: datetime | None = None


@dataclass(frozen=True)
class PracticeEvidence:
    event_id: str
    idempotency_key: str
    practice_item_id: str
    correct: bool
    mastery_probability: float
    confidence: float
    misconception_ids: tuple[str, ...]
    occurred_at: datetime
    synthetic: bool
    high_stakes_eligible: bool = False


@dataclass(frozen=True)
class PracticeAppendCommand:
    session_id: str
    expected_version: int
    idempotency_key: str
    event_json: str
    next_snapshot: PracticeSessionSnapshot


class PracticeEvidenceRepository(Protocol):
    def create_session(
        self,
        snapshot: PracticeSessionSnapshot,
        *,
        idempotency_key: str,
    ) -> PracticeSessionSnapshot: ...

    def load_session(
        self,
        session_id: str,
    ) -> PracticeSessionSnapshot | None: ...


    def append_evidence_and_update_snapshot(
        self,
        command: PracticeAppendCommand,
    ) -> PracticeSessionSnapshot: ...

    def list_events(
        self,
        session_id: str,
    ) -> list[str]: ...


def _aware_utc(value: datetime, *, name: str) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{name} must be timezone-aware")
    return value.astimezone(UTC)


def _require_nonempty(value: str, *, name: str) -> str:
    stripped = value.strip()
    if not stripped:
        raise ValueError(f"{name} must not be empty")
    return stripped


def _validate_snapshot(snapshot: PracticeSessionSnapshot) -> None:
    _require_nonempty(snapshot.session_id, name="session_id")
    _require_nonempty(snapshot.learner_pseudonym, name="learner_pseudonym")
    _require_nonempty(snapshot.target_skill_id, name="target_skill_id")

    if snapshot.version < 0:
        raise ValueError("version must be >= 0")
    if not 0.0 <= snapshot.mastery_probability <= 1.0:
        raise ValueError("mastery_probability must be between 0 and 1")
    if not 0.0 <= snapshot.confidence <= 1.0:
        raise ValueError("confidence must be between 0 and 1")
    if snapshot.consecutive_incorrect < 0:
        raise ValueError("consecutive_incorrect must be >= 0")
    if snapshot.consecutive_correct < 0:
        raise ValueError("consecutive_correct must be >= 0")
    if snapshot.successful_retrievals < 0:
        raise ValueError("successful_retrievals must be >= 0")
    if snapshot.next_review_due_at is not None:
        _aware_utc(snapshot.next_review_due_at, name="next_review_due_at")
    if snapshot.updated_at is not None:
        _aware_utc(snapshot.updated_at, name="updated_at")


def _validate_evidence(evidence: PracticeEvidence) -> None:
    _require_nonempty(evidence.event_id, name="event_id")
    _require_nonempty(evidence.idempotency_key, name="idempotency_key")
    _require_nonempty(evidence.practice_item_id, name="practice_item_id")
    _aware_utc(evidence.occurred_at, name="occurred_at")

    if not 0.0 <= evidence.mastery_probability <= 1.0:
        raise ValueError("mastery_probability must be between 0 and 1")
    if not 0.0 <= evidence.confidence <= 1.0:
        raise ValueError("confidence must be between 0 and 1")
    if evidence.high_stakes_eligible:
        raise ValueError("M3.1 practice evidence cannot be high-stakes eligible")


def new_practice_session(
    *,
    session_id: str,
    learner_pseudonym: str,
    target_skill_id: str,
    mastery_probability: float,
    confidence: float,
    prerequisite_gaps: tuple[str, ...] = (),
    now: datetime,
) -> PracticeSessionSnapshot:
    now_utc = _aware_utc(now, name="now")

    snapshot = PracticeSessionSnapshot(
        session_id=_require_nonempty(session_id, name="session_id"),
        learner_pseudonym=_require_nonempty(
            learner_pseudonym,
            name="learner_pseudonym",
        ),
        version=0,
        status="active",
        target_skill_id=_require_nonempty(
            target_skill_id,
            name="target_skill_id",
        ),
        mastery_probability=mastery_probability,
        confidence=confidence,
        prerequisite_gaps=tuple(
            sorted({gap.strip() for gap in prerequisite_gaps if gap.strip()})
        ),
        next_review_due_at=None,
        updated_at=now_utc,
    )

    _validate_snapshot(snapshot)
    return snapshot


def canonical_practice_event_json(
    *,
    snapshot: PracticeSessionSnapshot,
    evidence: PracticeEvidence,
    action_type: str,
    reason_code: str,
) -> str:
    _validate_snapshot(snapshot)
    _validate_evidence(evidence)

    payload = {
        "schema_version": PRACTICE_EVIDENCE_SCHEMA_VERSION,
        "contract_version": PRACTICE_PERSISTENCE_CONTRACT_VERSION,
        "event_id": evidence.event_id,
        "idempotency_key": evidence.idempotency_key,
        "learner_pseudonym": snapshot.learner_pseudonym,
        "session_pseudonym": snapshot.session_id,
        "sequence_no": snapshot.version + 1,
        "practice_item_id": evidence.practice_item_id,
        "skill_id": snapshot.target_skill_id,
        "correct": evidence.correct,
        "mastery_probability": evidence.mastery_probability,
        "confidence": evidence.confidence,
        "misconception_ids": list(evidence.misconception_ids),
        "action_type": action_type,
        "reason_code": reason_code,
        "policy_version": POLICY_VERSION,
        "occurred_at": _aware_utc(
            evidence.occurred_at,
            name="occurred_at",
        ).isoformat(),
        "source": "adaptive_practice",
        "synthetic": evidence.synthetic,
        "high_stakes_eligible": False,
        "production_eligible": False,
        "eligibility_reason": "teacher_review_pending_development_only",
    }

    forbidden_direct_pii = {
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

    if forbidden_direct_pii.intersection(payload):
        raise ValueError("direct PII fields are prohibited in practice evidence")

    return json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def transition_practice_state(
    snapshot: PracticeSessionSnapshot,
    evidence: PracticeEvidence,
) -> tuple[PracticeSessionSnapshot, str, str]:
    _validate_snapshot(snapshot)
    _validate_evidence(evidence)

    if snapshot.status != "active":
        raise ValueError("practice session is not active")

    occurred_at = _aware_utc(evidence.occurred_at, name="occurred_at")

    if evidence.correct:
        consecutive_correct = snapshot.consecutive_correct + 1
        consecutive_incorrect = 0
        successful_retrievals = snapshot.successful_retrievals + 1
        active_misconceptions: tuple[str, ...] = ()
    else:
        consecutive_correct = 0
        consecutive_incorrect = snapshot.consecutive_incorrect + 1
        successful_retrievals = snapshot.successful_retrievals
        active_misconceptions = tuple(
            sorted(
                {
                    value.strip()
                    for value in evidence.misconception_ids
                    if value.strip()
                }
            )
        )

    policy_state = PracticeState(
        target_skill_id=snapshot.target_skill_id,
        mastery_probability=evidence.mastery_probability,
        confidence=evidence.confidence,
        prerequisite_gaps=snapshot.prerequisite_gaps,
        active_misconception_ids=active_misconceptions,
        consecutive_incorrect=consecutive_incorrect,
        consecutive_correct=consecutive_correct,
        successful_retrievals=successful_retrievals,
        next_review_due_at=snapshot.next_review_due_at,
    )

    action = select_next_learning_action(
        policy_state,
        now=occurred_at,
    )

    if evidence.correct:
        review_due = next_spaced_review_at(
            occurred_at,
            successful_retrievals=successful_retrievals,
        )
    else:
        review_due = next_spaced_review_at(
            occurred_at,
            successful_retrievals=0,
        )

    next_snapshot = replace(
        snapshot,
        version=snapshot.version + 1,
        mastery_probability=evidence.mastery_probability,
        confidence=evidence.confidence,
        active_misconception_ids=active_misconceptions,
        consecutive_incorrect=consecutive_incorrect,
        consecutive_correct=consecutive_correct,
        successful_retrievals=successful_retrievals,
        next_review_due_at=review_due,
        last_action_type=action.action_type,
        policy_version=action.policy_version,
        updated_at=occurred_at,
    )

    _validate_snapshot(next_snapshot)

    return next_snapshot, action.action_type, action.reason_code


def build_practice_append_command(
    snapshot: PracticeSessionSnapshot,
    evidence: PracticeEvidence,
) -> PracticeAppendCommand:
    next_snapshot, action_type, reason_code = transition_practice_state(
        snapshot,
        evidence,
    )

    event_json = canonical_practice_event_json(
        snapshot=snapshot,
        evidence=evidence,
        action_type=action_type,
        reason_code=reason_code,
    )

    return PracticeAppendCommand(
        session_id=snapshot.session_id,
        expected_version=snapshot.version,
        idempotency_key=evidence.idempotency_key,
        event_json=event_json,
        next_snapshot=next_snapshot,
    )


def record_practice_evidence(
    repository: PracticeEvidenceRepository,
    snapshot: PracticeSessionSnapshot,
    evidence: PracticeEvidence,
) -> PracticeSessionSnapshot:
    command = build_practice_append_command(snapshot, evidence)
    return repository.append_evidence_and_update_snapshot(command)


class InMemoryPracticeEvidenceRepository:
    """Reference adapter for deterministic contract and lifecycle tests."""

    def __init__(self) -> None:
        self._sessions: dict[str, PracticeSessionSnapshot] = {}
        self._create_results: dict[str, PracticeSessionSnapshot] = {}
        self._event_results: dict[str, PracticeSessionSnapshot] = {}
        self._events: dict[str, list[str]] = {}

    def create_session(
        self,
        snapshot: PracticeSessionSnapshot,
        *,
        idempotency_key: str,
    ) -> PracticeSessionSnapshot:
        _validate_snapshot(snapshot)
        key = _require_nonempty(
            idempotency_key,
            name="idempotency_key",
        )

        existing_result = self._create_results.get(key)
        if existing_result is not None:
            return existing_result

        existing_session = self._sessions.get(snapshot.session_id)
        if existing_session is not None:
            raise PracticePersistenceConflictError(
                "session already exists with a different create key"
            )

        self._sessions[snapshot.session_id] = snapshot
        self._events[snapshot.session_id] = []
        self._create_results[key] = snapshot
        return snapshot

    def load_session(
        self,
        session_id: str,
    ) -> PracticeSessionSnapshot | None:
        return self._sessions.get(session_id)

    def list_sessions_for_learner(
        self,
        learner_pseudonym: str,
        *,
        limit: int = 100,
    ) -> list[PracticeSessionSnapshot]:
        learner = _require_nonempty(
            learner_pseudonym,
            name="learner_pseudonym",
        )

        if not 1 <= limit <= 100:
            raise ValueError(
                "limit must be between 1 and 100"
            )

        matches = [
            snapshot
            for snapshot in self._sessions.values()
            if snapshot.learner_pseudonym == learner
        ]

        matches.sort(
            key=lambda snapshot: snapshot.session_id
        )
        matches.sort(
            key=lambda snapshot: (
                snapshot.updated_at
                or datetime.min.replace(tzinfo=UTC)
            ),
            reverse=True,
        )

        return matches[:limit]

    def append_evidence_and_update_snapshot(
        self,
        command: PracticeAppendCommand,
    ) -> PracticeSessionSnapshot:
        replay = self._event_results.get(command.idempotency_key)
        if replay is not None:
            return replay

        current = self._sessions.get(command.session_id)
        if current is None:
            raise KeyError(f"unknown practice session: {command.session_id}")

        if current.version != command.expected_version:
            raise PracticePersistenceConflictError(
                "stale expected_version for practice evidence append"
            )

        if command.next_snapshot.session_id != command.session_id:
            raise ValueError("next snapshot session_id mismatch")
        if command.next_snapshot.version != current.version + 1:
            raise ValueError("next snapshot version must increment by one")

        parsed = json.loads(command.event_json)
        if parsed["session_pseudonym"] != command.session_id:
            raise ValueError("event session pseudonym mismatch")
        if parsed["idempotency_key"] != command.idempotency_key:
            raise ValueError("event idempotency key mismatch")
        if parsed["sequence_no"] != command.next_snapshot.version:
            raise ValueError("event sequence does not match next snapshot version")

        # Reference adapter applies event and snapshot as one logical mutation.
        self._events[command.session_id].append(command.event_json)
        self._sessions[command.session_id] = command.next_snapshot
        self._event_results[command.idempotency_key] = command.next_snapshot
        return command.next_snapshot

    def list_events(
        self,
        session_id: str,
    ) -> list[str]:
        return list(self._events.get(session_id, []))
