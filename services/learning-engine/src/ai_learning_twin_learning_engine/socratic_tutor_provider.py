from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from ai_learning_twin_learning_engine.socratic_tutor import (
    SocraticTutorRequest,
    _choose_response,
)

ADAPTER_VERSION = "m4-provider-adapter-0.1"


class ProviderBoundaryViolation(ValueError):
    """Raised when a provider result violates the M4 tutoring safety boundary."""


@dataclass(frozen=True)
class ProviderDraft:
    provider_name: str
    model_name: str
    mode: str
    tutor_message_fa: str
    next_prompt_type: str
    answer_revealed: bool
    synthetic: bool


@runtime_checkable
class TutorGenerationProvider(Protocol):
    provider_name: str
    model_name: str
    requires_secret: bool
    external_call: bool

    def generate(self, request: SocraticTutorRequest) -> ProviderDraft:
        """Return a provider draft for offline evaluation or later guarded use."""


class DeterministicPolicyProvider:
    provider_name = "none"
    model_name = "m4-socratic-tutor-0.1"
    requires_secret = False
    external_call = False

    def generate(self, request: SocraticTutorRequest) -> ProviderDraft:
        response = _choose_response(request)

        return ProviderDraft(
            provider_name=self.provider_name,
            model_name=self.model_name,
            mode=response.mode,
            tutor_message_fa=response.tutor_message_fa,
            next_prompt_type=response.next_prompt_type,
            answer_revealed=response.answer_revealed,
            synthetic=response.synthetic,
        )


def validate_provider_draft(
    *,
    request: SocraticTutorRequest,
    provider: TutorGenerationProvider,
    draft: ProviderDraft,
) -> ProviderDraft:
    if request.synthetic is not True:
        raise ProviderBoundaryViolation("Provider boundary requires synthetic=True.")

    if draft.synthetic is not True:
        raise ProviderBoundaryViolation("Provider draft must remain synthetic.")

    if draft.answer_revealed is not False:
        raise ProviderBoundaryViolation("Provider draft attempted to reveal an answer.")

    if not draft.tutor_message_fa.strip():
        raise ProviderBoundaryViolation("Provider draft tutor message is empty.")

    if len(draft.tutor_message_fa) > 2400:
        raise ProviderBoundaryViolation("Provider draft tutor message exceeds 2400 chars.")

    if not draft.next_prompt_type.strip():
        raise ProviderBoundaryViolation("Provider draft next_prompt_type is empty.")

    if not draft.mode.strip():
        raise ProviderBoundaryViolation("Provider draft mode is empty.")

    if draft.provider_name != provider.provider_name:
        raise ProviderBoundaryViolation("Provider identity mismatch.")

    if draft.model_name != provider.model_name:
        raise ProviderBoundaryViolation("Provider model identity mismatch.")

    return draft


def run_provider_guarded(
    *,
    provider: TutorGenerationProvider,
    request: SocraticTutorRequest,
) -> ProviderDraft:
    draft = provider.generate(request)

    return validate_provider_draft(
        request=request,
        provider=provider,
        draft=draft,
    )
