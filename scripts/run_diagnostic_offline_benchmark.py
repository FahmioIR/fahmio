from __future__ import annotations

import argparse
import json
from pathlib import Path

from ai_learning_twin_learning_engine.offline_evaluation import (
    load_synthetic_fixture,
    run_cohort_benchmark,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--curriculum-root", required=True)
    parser.add_argument("--fixture", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    curriculum_root = Path(args.curriculum_root).resolve()
    fixture_path = Path(args.fixture).resolve()
    output_path = Path(args.output).resolve()

    fixture = load_synthetic_fixture(fixture_path)
    report = run_cohort_benchmark(curriculum_root, fixture)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(
            report.model_dump(mode="json"),
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print("M2.2 OFFLINE COHORT BENCHMARK: PASS")
    print(f"scenarios: {report.scenario_count}")
    print(f"events: {report.event_count}")
    print(
        "diagnostic coverage: "
        f"{report.diagnostic_coverage_count}"
    )
    print(
        "chapter coverage: "
        + ",".join(report.chapter_coverage)
    )
    print(
        "brier score: "
        f"{report.aggregate_calibration.brier_score}"
    )
    print(
        "log loss: "
        f"{report.aggregate_calibration.log_loss}"
    )
    print(
        "ECE: "
        f"{report.aggregate_calibration.expected_calibration_error}"
    )
    print(
        "report SHA256: "
        f"{report.canonical_report_sha256}"
    )
    print("synthetic_only: true")
    print("validated_for_high_stakes_use: false")


if __name__ == "__main__":
    main()
