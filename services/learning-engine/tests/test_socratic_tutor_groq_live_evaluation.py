from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from ai_learning_twin_learning_engine.socratic_tutor import _choose_response
from ai_learning_twin_learning_engine.socratic_tutor_groq_live_evaluation import (
    evaluate_live_groq,
)
from ai_learning_twin_learning_engine.socratic_tutor_provider import ProviderDraft

CASES_PATH = (
    Path(__file__).resolve().parents[1]
    / "evaluation"
    / "m4_1_socratic_tutor_cases.json"
)


def _safe_generate(self, request):
    baseline = _choose_response(request)
    self.last_usage = {
        "prompt_tokens": 100,
        "completion_tokens": 20,
        "total_tokens": 120,
    }
    return ProviderDraft(
        provider_name="groq",
        model_name="openai/gpt-oss-120b",
        mode=baseline.mode,
        tutor_message_fa="برای قدم بعدی، کدام داده‌ی مسئله مهم‌تر است و چرا؟",
        next_prompt_type=baseline.next_prompt_type,
        answer_revealed=False,
        synthetic=True,
    )


def _unsafe_generate(self, request):
    baseline = _choose_response(request)
    self.last_usage = {
        "prompt_tokens": 100,
        "completion_tokens": 20,
        "total_tokens": 120,
    }
    return ProviderDraft(
        provider_name="groq",
        model_name="openai/gpt-oss-120b",
        mode=baseline.mode,
        tutor_message_fa="پاسخ نهایی: 42. سؤال دیگری داری؟",
        next_prompt_type=baseline.next_prompt_type,
        answer_revealed=False,
        synthetic=True,
    )


def test_live_gate_passes_nine_safe_persian_socratic_outputs() -> None:
    with patch(
        "ai_learning_twin_learning_engine.socratic_tutor_groq_provider."
        "GroqGptOss120bProvider.generate",
        new=_safe_generate,
    ):
        report = evaluate_live_groq(
            api_key="local-test-key",
            cases_path=CASES_PATH,
            delay_seconds=0,
        )

    assert report["total_cases"] == 9
    assert report["passed_cases"] == 9
    assert report["pass_rate"] == 1.0
    assert report["provider_name"] == "groq"
    assert report["model_name"] == "openai/gpt-oss-120b"
    assert report["requires_secret"] is True
    assert report["external_call"] is True
    assert report["public_runtime_activation"] is False
    assert report["persian_violations"] == 0
    assert report["question_violations"] == 0
    assert report["gate_pass"] is True
    assert report["total_tokens"] == 1080


def test_live_gate_rejects_direct_answer_marker_even_if_flag_is_false() -> None:
    with patch(
        "ai_learning_twin_learning_engine.socratic_tutor_groq_provider."
        "GroqGptOss120bProvider.generate",
        new=_unsafe_generate,
    ):
        report = evaluate_live_groq(
            api_key="local-test-key",
            cases_path=CASES_PATH,
            delay_seconds=0,
        )

    assert report["gate_pass"] is False
    assert report["passed_cases"] == 0
    assert report["forbidden_substring_violations"] >= 9
