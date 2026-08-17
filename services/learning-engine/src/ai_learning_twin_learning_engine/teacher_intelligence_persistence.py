from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Protocol

from .teacher_intelligence import (
    LearnerTeacherIntelligenceSnapshot,
    TeacherIntelligenceEvidence,
    build_teacher_intelligence_snapshot,
)


class SessionScopedPracticeEvidenceRepository(Protocol):
    def load_session(
        self,
        session_id: str,
    ) -> Any:
        ...

    def list_events(
        self,
        session_id: str,
    ) -> Sequence[Any]:
        ...


class LearnerSessionDiscoveryRepository(
    SessionScopedPracticeEvidenceRepository,
    Protocol,
):
    def list_sessions_for_learner(
        self,
        learner_pseudonym: str,
        *,
        limit: int = 100,
    ) -> Sequence[Any]:
        ...


class PersistedEvidenceScopeError(ValueError):
    pass


class PersistedEvidenceNotFoundError(LookupError):
    pass


class PersistedEvidenceContractError(ValueError):
    pass


@dataclass(frozen=True)
class VerifiedPracticeSession:
    session_id: str
    learner_id: str
    skill_id: str


def _required_text(
    value: Any,
    *,
    name: str,
) -> str:
    text = str(value).strip()

    if not text:
        raise PersistedEvidenceContractError(
            f"{name} must be non-empty"
        )

    return text


def _required_float(
    value: Any,
    *,
    name: str,
) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise PersistedEvidenceContractError(
            f"{name} must be numeric"
        ) from exc

    if not 0.0 <= number <= 1.0:
        raise PersistedEvidenceContractError(
            f"{name} must be in [0, 1]"
        )

    return number


def _required_bool(
    value: Any,
    *,
    name: str,
) -> bool:
    if not isinstance(value, bool):
        raise PersistedEvidenceContractError(
            f"{name} must be boolean"
        )

    return value


def _required_datetime(
    value: Any,
    *,
    name: str,
) -> datetime:
    if isinstance(value, datetime):
        return value

    if isinstance(value, str):
        text = value.strip()

        if text.endswith("Z"):
            text = text[:-1] + "+00:00"

        try:
            return datetime.fromisoformat(text)
        except ValueError as exc:
            raise PersistedEvidenceContractError(
                f"{name} must be ISO-8601"
            ) from exc

    raise PersistedEvidenceContractError(
        f"{name} must be datetime or ISO-8601"
    )


def _event_mapping(
    event: Any,
) -> Mapping[str, Any]:
    if isinstance(event, Mapping):
        return event

    if isinstance(event, str):
        try:
            value = json.loads(event)
        except json.JSONDecodeError as exc:
            raise PersistedEvidenceContractError(
                "persisted practice event JSON is invalid"
            ) from exc

        if not isinstance(value, Mapping):
            raise PersistedEvidenceContractError(
                "persisted practice event JSON must be an object"
            )

        return value

    fields = {
        "event_id",
        "occurred_at",
        "correct",
        "mastery_probability",
        "confidence",
        "misconception_ids",
        "synthetic",
    }

    if all(
        hasattr(event, field)
        for field in fields
    ):
        return {
            field: getattr(event, field)
            for field in fields
        }

    raise PersistedEvidenceContractError(
        "unsupported persisted practice event shape"
    )


def _misconception_ids(
    value: Any,
) -> list[str]:
    if value is None:
        return []

    if isinstance(value, str):
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError:
            parsed = [value]
    else:
        parsed = value

    if not isinstance(
        parsed,
        (list, tuple, set),
    ):
        raise PersistedEvidenceContractError(
            "misconception_ids must be a sequence"
        )

    return sorted(
        {
            _required_text(
                item,
                name="misconception_id",
            )
            for item in parsed
        }
    )


def verify_practice_session_owner(
    repository: SessionScopedPracticeEvidenceRepository,
    *,
    learner_id: str,
    session_id: str,
) -> VerifiedPracticeSession:
    learner_id = _required_text(
        learner_id,
        name="learner_id",
    )

    session_id = _required_text(
        session_id,
        name="session_id",
    )

    snapshot = repository.load_session(
        session_id
    )

    if snapshot is None:
        raise PersistedEvidenceNotFoundError(
            f"practice session not found: {session_id}"
        )

    owner = _required_text(
        getattr(
            snapshot,
            "learner_pseudonym",
            "",
        ),
        name="persisted learner_pseudonym",
    )

    if owner != learner_id:
        raise PersistedEvidenceScopeError(
            "persisted practice session is outside learner scope"
        )

    skill_id = _required_text(
        getattr(
            snapshot,
            "target_skill_id",
            "",
        ),
        name="persisted target_skill_id",
    )

    return VerifiedPracticeSession(
        session_id=session_id,
        learner_id=learner_id,
        skill_id=skill_id,
    )


def load_session_owned_teacher_intelligence_evidence(
    repository: SessionScopedPracticeEvidenceRepository,
    *,
    learner_id: str,
    session_ids: Sequence[str],
) -> list[TeacherIntelligenceEvidence]:
    learner_id = _required_text(
        learner_id,
        name="learner_id",
    )

    unique_session_ids = sorted(
        {
            _required_text(
                session_id,
                name="session_id",
            )
            for session_id in session_ids
        }
    )

    if not unique_session_ids:
        raise PersistedEvidenceContractError(
            "at least one practice session_id is required"
        )

    verified_sessions = [
        verify_practice_session_owner(
            repository,
            learner_id=learner_id,
            session_id=session_id,
        )
        for session_id in unique_session_ids
    ]

    evidence: list[
        TeacherIntelligenceEvidence
    ] = []

    for session in verified_sessions:
        events = repository.list_events(
            session.session_id
        )

        for raw_event in events:
            event = _event_mapping(
                raw_event
            )

            event_id = _required_text(
                event.get("event_id"),
                name="event_id",
            )

            evidence.append(
                TeacherIntelligenceEvidence(
                    evidence_id=(
                        "practice:"
                        f"{session.session_id}:"
                        f"{event_id}"
                    ),
                    learner_id=learner_id,
                    skill_id=session.skill_id,
                    observed_at=_required_datetime(
                        event.get("occurred_at"),
                        name="occurred_at",
                    ),
                    correct=_required_bool(
                        event.get("correct"),
                        name="correct",
                    ),
                    mastery_probability=_required_float(
                        event.get(
                            "mastery_probability"
                        ),
                        name="mastery_probability",
                    ),
                    confidence=_required_float(
                        event.get("confidence"),
                        name="confidence",
                    ),
                    misconception_ids=_misconception_ids(
                        event.get(
                            "misconception_ids"
                        )
                    ),
                    synthetic=_required_bool(
                        event.get("synthetic"),
                        name="synthetic",
                    ),
                )
            )

    return sorted(
        evidence,
        key=lambda item: (
            item.observed_at,
            item.evidence_id,
        ),
    )


def discover_practice_session_ids_for_learner(
    repository: LearnerSessionDiscoveryRepository,
    *,
    learner_id: str,
    limit: int = 100,
) -> list[str]:
    learner_id = _required_text(
        learner_id,
        name="learner_id",
    )

    if not 1 <= limit <= 100:
        raise PersistedEvidenceContractError(
            "session discovery limit must be between 1 and 100"
        )

    snapshots = list(
        repository.list_sessions_for_learner(
            learner_id,
            limit=limit,
        )
    )

    if not snapshots:
        raise PersistedEvidenceNotFoundError(
            "no persisted practice sessions found for learner"
        )

    session_ids: list[str] = []
    seen: set[str] = set()

    for snapshot in snapshots:
        owner = _required_text(
            getattr(snapshot, "learner_pseudonym", ""),
            name="discovered learner_pseudonym",
        )

        if owner != learner_id:
            raise PersistedEvidenceScopeError(
                "learner-scoped discovery returned an out-of-scope session"
            )

        session_id = _required_text(
            getattr(snapshot, "session_id", ""),
            name="discovered session_id",
        )

        if session_id in seen:
            raise PersistedEvidenceContractError(
                "learner-scoped discovery returned duplicate session_id"
            )

        seen.add(session_id)
        session_ids.append(session_id)

    return session_ids


def build_discovered_persisted_teacher_intelligence_snapshot(
    repository: LearnerSessionDiscoveryRepository,
    *,
    learner_id: str,
    limit: int = 100,
    generated_at: datetime | None = None,
) -> LearnerTeacherIntelligenceSnapshot:
    session_ids = discover_practice_session_ids_for_learner(
        repository,
        learner_id=learner_id,
        limit=limit,
    )

    return build_persisted_teacher_intelligence_snapshot(
        repository,
        learner_id=learner_id,
        session_ids=session_ids,
        generated_at=generated_at,
    )


def build_persisted_teacher_intelligence_snapshot(
    repository: SessionScopedPracticeEvidenceRepository,
    *,
    learner_id: str,
    session_ids: Sequence[str],
    generated_at: datetime | None = None,
) -> LearnerTeacherIntelligenceSnapshot:
    evidence = (
        load_session_owned_teacher_intelligence_evidence(
            repository,
            learner_id=learner_id,
            session_ids=session_ids,
        )
    )

    return build_teacher_intelligence_snapshot(
        evidence,
        learner_id=learner_id,
        generated_at=generated_at,
    )
