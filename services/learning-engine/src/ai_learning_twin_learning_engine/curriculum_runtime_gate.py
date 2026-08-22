from dataclasses import dataclass


@dataclass(frozen=True)
class CurriculumSelectionDecision:
    curriculum_id: str
    state: str
    allowed: bool
    reason: str


ALLOWED_STATES = {"teacher-reviewed", "accepted"}


def select_curriculum(curriculum_id: str, state: str) -> CurriculumSelectionDecision:
    allowed = state in ALLOWED_STATES
    return CurriculumSelectionDecision(
        curriculum_id=curriculum_id,
        state=state,
        allowed=allowed,
        reason="allowed lifecycle state" if allowed else "curriculum lifecycle state is not permitted",
    )
