from __future__ import annotations

from pathlib import Path

from ai_learning_twin_learning_engine.offline_evaluation import (
    load_synthetic_fixture,
    run_cohort_benchmark,
)


REPO_ROOT = Path(__file__).resolve().parents[3]
CURRICULUM_ROOT = (
    REPO_ROOT
    / "data"
    / "curriculum"
    / "ir"
    / "math"
    / "g8"
)
FIXTURE_PATH = (
    REPO_ROOT
    / "data"
    / "evaluation"
    / "m2"
    / "synthetic-diagnostic-cohort-v1.json"
)


def test_fixture_is_explicitly_synthetic_and_not_human_evidence() -> None:
    fixture = load_synthetic_fixture(FIXTURE_PATH)

    assert fixture.synthetic_only is True
    assert fixture.must_not_be_used_as_human_evidence is True
    assert len(fixture.scenarios) >= 6


def test_cohort_replay_is_bitwise_deterministic_at_report_hash() -> None:
    fixture = load_synthetic_fixture(FIXTURE_PATH)

    first = run_cohort_benchmark(CURRICULUM_ROOT, fixture)
    second = run_cohort_benchmark(CURRICULUM_ROOT, fixture)

    assert first.canonical_report_sha256 == second.canonical_report_sha256
    assert first.model_dump(mode="json") == second.model_dump(mode="json")


def test_benchmark_covers_all_six_available_chapters() -> None:
    fixture = load_synthetic_fixture(FIXTURE_PATH)
    report = run_cohort_benchmark(CURRICULUM_ROOT, fixture)

    assert report.chapter_coverage == [
        "IR-MATH-G8-CH-01",
        "IR-MATH-G8-CH-02",
        "IR-MATH-G8-CH-03",
        "IR-MATH-G8-CH-04",
        "IR-MATH-G8-CH-05",
        "IR-MATH-G8-CH-06",
    ]
    assert report.event_count >= 48
    assert report.diagnostic_coverage_count >= 24


def test_aggregate_calibration_metrics_are_bounded_and_present() -> None:
    fixture = load_synthetic_fixture(FIXTURE_PATH)
    report = run_cohort_benchmark(CURRICULUM_ROOT, fixture)

    calibration = report.aggregate_calibration

    assert calibration.count == report.event_count
    assert calibration.brier_score is not None
    assert 0.0 <= calibration.brier_score <= 1.0
    assert calibration.log_loss is not None
    assert calibration.log_loss >= 0.0
    assert calibration.expected_calibration_error is not None
    assert 0.0 <= calibration.expected_calibration_error <= 1.0


def test_benchmark_never_claims_high_stakes_validation() -> None:
    fixture = load_synthetic_fixture(FIXTURE_PATH)
    report = run_cohort_benchmark(CURRICULUM_ROOT, fixture)

    assert report.synthetic_only is True
    assert report.must_not_be_used_as_human_evidence is True
    assert report.development_only is True
    assert report.validated_for_high_stakes_use is False
    assert report.aggregate_calibration.development_only is True
    assert (
        report.aggregate_calibration.validated_for_high_stakes_use
        is False
    )


def test_each_scenario_has_deterministic_event_hash() -> None:
    fixture = load_synthetic_fixture(FIXTURE_PATH)
    report = run_cohort_benchmark(CURRICULUM_ROOT, fixture)

    hashes = [
        result.canonical_event_sha256
        for result in report.scenario_results
    ]

    assert all(len(value) == 64 for value in hashes)
    assert len(set(hashes)) == len(hashes)
