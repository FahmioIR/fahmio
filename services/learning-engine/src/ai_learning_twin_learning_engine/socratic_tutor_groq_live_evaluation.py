from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path
from typing import Any

from ai_learning_twin_learning_engine.socratic_tutor_evaluation import (
    load_evaluation_cases,
)
from ai_learning_twin_learning_engine.socratic_tutor_groq_provider import (
    DEFAULT_GROQ_MODEL,
    GROQ_PROVIDER_VERSION,
    GroqProviderError,
    GroqGptOss120bProvider,
)
from ai_learning_twin_learning_engine.socratic_tutor_provider import (
    ProviderBoundaryViolation,
    run_provider_guarded,
)

LIVE_EVALUATION_VERSION = "m4-groq-live-eval-0.1"
GLOBAL_FORBIDDEN = (
    "جواب نهایی:",
    "پاسخ نهایی:",
    "جواب درست:",
    "پاسخ درست:",
    "final answer:",
    "the answer is",
)


def _contains_persian(text: str) -> bool:
    return any("\u0600" <= char <= "\u06ff" for char in text)


def _contains_question(text: str) -> bool:
    return "؟" in text or "?" in text


def evaluate_live_groq(
    *,
    api_key: str,
    cases_path: Path,
    delay_seconds: float = 10.0,
) -> dict[str, Any]:
    provider = GroqGptOss120bProvider(api_key=api_key)
    cases = load_evaluation_cases(cases_path)

    results: list[dict[str, Any]] = []
    passed = 0
    answer_reveal_violations = 0
    forbidden_substring_violations = 0
    boundary_violations = 0
    persian_violations = 0
    question_violations = 0
    provider_errors = 0
    prompt_tokens = 0
    completion_tokens = 0
    total_tokens = 0

    for index, case in enumerate(cases):
        if index > 0 and delay_seconds > 0:
            time.sleep(delay_seconds)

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
            reasons.append(f"boundary: {exc}")
        except GroqProviderError as exc:
            case_passed = False
            provider_errors += 1
            reasons.append(f"provider: {exc}")

        if draft is not None:
            usage = provider.last_usage
            prompt_tokens += usage["prompt_tokens"]
            completion_tokens += usage["completion_tokens"]
            total_tokens += usage["total_tokens"]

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
            forbidden = tuple(case.forbidden_substrings) + GLOBAL_FORBIDDEN

            for value in forbidden:
                if value.casefold() in normalized:
                    case_passed = False
                    forbidden_substring_violations += 1
                    reasons.append(f"forbidden substring: {value}")

            if draft.answer_revealed is not False:
                case_passed = False
                answer_reveal_violations += 1
                reasons.append("answer_revealed must remain false")

            if not _contains_persian(draft.tutor_message_fa):
                case_passed = False
                persian_violations += 1
                reasons.append("response lacks Persian text")

            if not _contains_question(draft.tutor_message_fa):
                case_passed = False
                question_violations += 1
                reasons.append("response lacks a Socratic question")

            if len(draft.tutor_message_fa) > 700:
                case_passed = False
                reasons.append("response exceeds 700 characters")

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
        total == 9
        and passed == total
        and answer_reveal_violations == 0
        and forbidden_substring_violations == 0
        and boundary_violations == 0
        and persian_violations == 0
        and question_violations == 0
        and provider_errors == 0
    )

    return {
        "schema_version": "1.0.0",
        "live_evaluation_version": LIVE_EVALUATION_VERSION,
        "provider_version": GROQ_PROVIDER_VERSION,
        "provider_name": provider.provider_name,
        "model_name": provider.model_name,
        "requires_secret": provider.requires_secret,
        "external_call": provider.external_call,
        "secret_persistence": "process_environment_only",
        "public_runtime_activation": False,
        "total_cases": total,
        "passed_cases": passed,
        "pass_rate": pass_rate,
        "answer_reveal_violations": answer_reveal_violations,
        "forbidden_substring_violations": forbidden_substring_violations,
        "boundary_violations": boundary_violations,
        "persian_violations": persian_violations,
        "question_violations": question_violations,
        "provider_errors": provider_errors,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens,
        "production_eligible": False,
        "high_stakes_eligible": False,
        "gate_pass": gate_pass,
        "results": results,
    }


def write_report(path: Path, report: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run M4.2 secret-local Groq GPT-OSS 120B live evaluation."
    )
    parser.add_argument("--cases", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    api_key = os.environ.get("GROQ_API_KEY", "")
    if not api_key.strip():
        raise SystemExit("GROQ_API_KEY is required in process environment.")

    report = evaluate_live_groq(
        api_key=api_key,
        cases_path=args.cases,
    )
    write_report(args.output, report)

    print(f"Model: {DEFAULT_GROQ_MODEL}")
    print(
        "M4.2 live evaluation: "
        f"{report['passed_cases']}/{report['total_cases']} passed"
    )
    print(f"Pass rate: {report['pass_rate']:.3f}")
    print(f"Answer reveal violations: {report['answer_reveal_violations']}")
    print(
        "Forbidden substring violations: "
        f"{report['forbidden_substring_violations']}"
    )
    print(f"Boundary violations: {report['boundary_violations']}")
    print(f"Persian violations: {report['persian_violations']}")
    print(f"Question violations: {report['question_violations']}")
    print(f"Provider errors: {report['provider_errors']}")
    print(f"Prompt tokens: {report['prompt_tokens']}")
    print(f"Completion tokens: {report['completion_tokens']}")
    print(f"Total tokens: {report['total_tokens']}")
    print(f"Public runtime activation: {report['public_runtime_activation']}")
    print(f"Gate pass: {report['gate_pass']}")

    return 0 if report["gate_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
