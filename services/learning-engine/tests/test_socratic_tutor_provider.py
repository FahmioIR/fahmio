from __future__ import annotations

import pytest

from ai_learning_twin_learning_engine.socratic_tutor import SocraticTutorRequest
from ai_learning_twin_learning_engine.socratic_tutor_provider import (
    ADAPTER_VERSION,
    DeterministicPolicyProvider,
    ProviderBoundaryViolation,
    ProviderDraft,
    run_provider_guarded,
)


def _request() -> SocraticTutorRequest:
    return SocraticTutorRequest(
        session_id="ses_m41_provider_12345678",
        target_skill_id="IR-MATH-G8-NUM-004",
        learner_message="نمی‌دانم از کجا شروع کنم",
        synthetic=True,
    )


def test_adapter_version_and_deterministic_provider_metadata() -> None:
    provider = DeterministicPolicyProvider()

    assert ADAPTER_VERSION == "m4-provider-adapter-0.1"
    assert provider.provider_name == "none"
    assert provider.model_name == "m4-socratic-tutor-0.1"
    assert provider.requires_secret is False
    assert provider.external_call is False


def test_guarded_provider_preserves_no_answer_reveal_boundary() -> None:
    provider = DeterministicPolicyProvider()

    draft = run_provider_guarded(
        provider=provider,
        request=_request(),
    )

    assert draft.answer_revealed is False
    assert draft.synthetic is True
    assert draft.provider_name == "none"
    assert draft.tutor_message_fa


class _AnswerRevealingProvider:
    provider_name = "fake"
    model_name = "fake-model"
    requires_secret = False
    external_call = False

    def generate(self, request: SocraticTutorRequest) -> ProviderDraft:
        return ProviderDraft(
            provider_name=self.provider_name,
            model_name=self.model_name,
            mode="probe",
            tutor_message_fa="جواب نهایی: 42",
            next_prompt_type="unsafe",
            answer_revealed=True,
            synthetic=True,
        )


def test_guard_rejects_provider_answer_reveal() -> None:
    with pytest.raises(
        ProviderBoundaryViolation,
        match="reveal",
    ):
        run_provider_guarded(
            provider=_AnswerRevealingProvider(),
            request=_request(),
        )


class _IdentityMismatchProvider:
    provider_name = "expected-provider"
    model_name = "expected-model"
    requires_secret = False
    external_call = False

    def generate(self, request: SocraticTutorRequest) -> ProviderDraft:
        return ProviderDraft(
            provider_name="different-provider",
            model_name=self.model_name,
            mode="probe",
            tutor_message_fa="یک سؤال امن",
            next_prompt_type="restate_goal",
            answer_revealed=False,
            synthetic=True,
        )


def test_guard_rejects_provider_identity_mismatch() -> None:
    with pytest.raises(
        ProviderBoundaryViolation,
        match="identity mismatch",
    ):
        run_provider_guarded(
            provider=_IdentityMismatchProvider(),
            request=_request(),
        )


def test_guard_rejects_non_synthetic_request_even_if_constructed_unsafely() -> None:
    request = SocraticTutorRequest.model_construct(
        session_id="ses_m41_non_syn_12345678",
        target_skill_id="IR-MATH-G8-NUM-004",
        practice_item_id=None,
        learner_message="test",
        evidence_correct=None,
        misconception_ids=[],
        hint_level=0,
        mastery_probability=0.5,
        confidence=0.5,
        synthetic=False,
    )

    with pytest.raises(
        ProviderBoundaryViolation,
        match="synthetic=True",
    ):
        run_provider_guarded(
            provider=DeterministicPolicyProvider(),
            request=request,
        )
