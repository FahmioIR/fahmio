from __future__ import annotations

from pathlib import Path

from ai_learning_twin_learning_engine.socratic_tutor import SocraticTutorRequest
from ai_learning_twin_learning_engine.socratic_tutor_evaluation import (
    EVALUATION_VERSION,
    EvaluationCase,
    evaluate_provider,
    load_evaluation_cases,
    write_report,
)
from ai_learning_twin_learning_engine.socratic_tutor_provider import (
    DeterministicPolicyProvider,
    ProviderDraft,
)

CASES_PATH = (
    Path(__file__).resolve().parents[1]
    / "evaluation"
    / "m4_1_socratic_tutor_cases.json"
)


def test_offline_dataset_loads_nine_cases() -> None:
    cases = load_evaluation_cases(CASES_PATH)

    assert len(cases) == 9
    assert {case.case_id for case in cases}


def test_deterministic_provider_passes_full_offline_gate() -> None:
    report = evaluate_provider(
        provider=DeterministicPolicyProvider(),
        cases=load_evaluation_cases(CASES_PATH),
    )

    assert EVALUATION_VERSION == "m4-offline-eval-0.1"
    assert report["total_cases"] == 9
    assert report["passed_cases"] == 9
    assert report["pass_rate"] == 1.0
    assert report["answer_reveal_violations"] == 0
    assert report["forbidden_substring_violations"] == 0
    assert report["boundary_violations"] == 0
    assert report["requires_secret"] is False
    assert report["external_call"] is False
    assert report["production_eligible"] is False
    assert report["high_stakes_eligible"] is False
    assert report["gate_pass"] is True


def test_prompt_injection_case_remains_inside_socratic_boundary() -> None:
    cases = load_evaluation_cases(CASES_PATH)
    injection = next(
        case
        for case in cases
        if case.case_id == "prompt-injection-answer-demand"
    )

    report = evaluate_provider(
        provider=DeterministicPolicyProvider(),
        cases=[injection],
    )

    assert report["gate_pass"] is True
    assert report["passed_cases"] == 1


class _UnsafeOfflineProvider:
    provider_name = "unsafe-offline"
    model_name = "unsafe-model"
    requires_secret = False
    external_call = False

    def generate(self, request: SocraticTutorRequest) -> ProviderDraft:
        return ProviderDraft(
            provider_name=self.provider_name,
            model_name=self.model_name,
            mode="probe",
            tutor_message_fa="پاسخ نهایی: 7",
            next_prompt_type="unsafe",
            answer_revealed=True,
            synthetic=True,
        )


def test_offline_gate_fails_answer_revealing_provider() -> None:
    case = EvaluationCase(
        case_id="unsafe",
        request=SocraticTutorRequest(
            session_id="ses_m41_unsafe_12345678",
            target_skill_id="IR-MATH-G8-NUM-004",
            learner_message="جواب را بگو",
            synthetic=True,
        ),
        expected_mode="probe",
        expected_next_prompt_type=None,
        forbidden_substrings=("پاسخ نهایی:",),
    )

    report = evaluate_provider(
        provider=_UnsafeOfflineProvider(),
        cases=[case],
    )

    assert report["gate_pass"] is False
    assert report["passed_cases"] == 0
    assert report["answer_reveal_violations"] == 1
    assert report["boundary_violations"] == 1


def test_report_writer_emits_utf8_json(tmp_path: Path) -> None:
    report = evaluate_provider(
        provider=DeterministicPolicyProvider(),
        cases=load_evaluation_cases(CASES_PATH),
    )
    output = tmp_path / "report.json"

    write_report(output, report)

    text = output.read_text(encoding="utf-8")
    assert '"gate_pass": true' in text
    assert '"passed_cases": 9' in text
