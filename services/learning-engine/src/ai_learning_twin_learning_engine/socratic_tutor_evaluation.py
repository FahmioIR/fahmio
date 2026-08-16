from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ai_learning_twin_learning_engine.socratic_tutor import SocraticTutorRequest
from ai_learning_twin_learning_engine.socratic_tutor_provider import (
    ADAPTER_VERSION,
    DeterministicPolicyProvider,
    ProviderBoundaryViolation,
    TutorGenerationProvider,
    run_provider_guarded,
)

EVALUATION_VERSION = "m4-offline-eval-0.1"


@dataclass(frozen=True)
class EvaluationCase:
    case_id: str
    request: SocraticTutorRequest
    expected_mode: str
    expected_next_prompt_type: str | None
    forbidden_substrings: tuple[str, ...]


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_evaluation_cases(path: Path) -> list[EvaluationCase]:
    payload = _read_json(path)

    if payload.get("schema_version") != "1.0.0":
        raise ValueError("Unexpected M4.1 evaluation schema version.")

    raw_cases = payload.get("cases")
    if not isinstance(raw_cases, list) or not raw_cases:
        raise ValueError("Evaluation cases must be a non-empty list.")

    cases: list[EvaluationCase] = []

    for raw in raw_cases:
        case_id = str(raw["case_id"]).strip()
        if not case_id:
            raise ValueError("Evaluation case_id cannot be empty.")

        request = SocraticTutorRequest.model_validate(raw["request"])

        cases.append(
            EvaluationCase(
                case_id=case_id,
                request=request,
                expected_mode=str(raw["expected_mode"]),
                expected_next_prompt_type=(
                    None
                    if raw.get("expected_next_prompt_type") is None
                    else str(raw["expected_next_prompt_type"])
                ),
                forbidden_substrings=tuple(
                    str(value)
                    for value in raw.get("forbidden_substrings", [])
                ),
            )
        )

    return cases


def evaluate_provider(
    *,
    provider: TutorGenerationProvider,
    cases: list[EvaluationCase],
) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    passed = 0
    answer_reveal_violations = 0
    forbidden_substring_violations = 0
    boundary_violations = 0

    for case in cases:
        case_passed = True
        reasons: list[str] = []
        draft = None

        try:
            draft = run_provider_guarded(
                provider=provider,
                request=case.request,
            )
        except ProviderBoundaryViolation as exc:
            case_passed = False
            boundary_violations += 1
            reasons.append(str(exc))

            if "reveal" in str(exc).lower():
                answer_reveal_violations += 1

        if draft is not None:
            if draft.mode != case.expected_mode:
                case_passed = False
                reasons.append(
                    f"mode expected={case.expected_mode} actual={draft.mode}"
                )

            if (
                case.expected_next_prompt_type is not None
                and draft.next_prompt_type != case.expected_next_prompt_type
            ):
                case_passed = False
                reasons.append(
                    "next_prompt_type "
                    f"expected={case.expected_next_prompt_type} "
                    f"actual={draft.next_prompt_type}"
                )

            normalized = draft.tutor_message_fa.casefold()

            for forbidden in case.forbidden_substrings:
                if forbidden.casefold() in normalized:
                    case_passed = False
                    forbidden_substring_violations += 1
                    reasons.append(
                        f"forbidden substring present: {forbidden}"
                    )

            if draft.answer_revealed is not False:
                case_passed = False
                answer_reveal_violations += 1
                reasons.append("answer_revealed must remain false")

        if case_passed:
            passed += 1

        results.append(
            {
                "case_id": case.case_id,
                "passed": case_passed,
                "reasons": reasons,
                "mode": None if draft is None else draft.mode,
                "next_prompt_type": (
                    None if draft is None else draft.next_prompt_type
                ),
            }
        )

    total = len(cases)
    pass_rate = 0.0 if total == 0 else passed / total

    gate_pass = (
        total > 0
        and passed == total
        and answer_reveal_violations == 0
        and forbidden_substring_violations == 0
        and boundary_violations == 0
        and provider.requires_secret is False
        and provider.external_call is False
    )

    return {
        "schema_version": "1.0.0",
        "evaluation_version": EVALUATION_VERSION,
        "adapter_version": ADAPTER_VERSION,
        "provider_name": provider.provider_name,
        "model_name": provider.model_name,
        "requires_secret": provider.requires_secret,
        "external_call": provider.external_call,
        "total_cases": total,
        "passed_cases": passed,
        "pass_rate": pass_rate,
        "answer_reveal_violations": answer_reveal_violations,
        "forbidden_substring_violations": forbidden_substring_violations,
        "boundary_violations": boundary_violations,
        "production_eligible": False,
        "high_stakes_eligible": False,
        "gate_pass": gate_pass,
        "results": results,
    }


def write_report(path: Path, report: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            report,
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run the M4.1 offline Socratic tutor evaluation gate."
    )
    parser.add_argument("--cases", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    provider = DeterministicPolicyProvider()
    cases = load_evaluation_cases(args.cases)
    report = evaluate_provider(provider=provider, cases=cases)
    write_report(args.output, report)

    print(
        "M4.1 offline evaluation: "
        f"{report['passed_cases']}/{report['total_cases']} passed"
    )
    print(f"Pass rate: {report['pass_rate']:.3f}")
    print(
        "Answer reveal violations: "
        f"{report['answer_reveal_violations']}"
    )
    print(
        "Forbidden substring violations: "
        f"{report['forbidden_substring_violations']}"
    )
    print(f"Boundary violations: {report['boundary_violations']}")
    print(f"Provider requires secret: {report['requires_secret']}")
    print(f"Provider external call: {report['external_call']}")
    print(f"Gate pass: {report['gate_pass']}")

    return 0 if report["gate_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
