from __future__ import annotations

import pytest

from ai_learning_twin_learning_engine.calibration import (
    CalibrationPoint,
    evaluate_calibration,
)


def test_empty_calibration_report_is_explicit() -> None:
    report = evaluate_calibration([])
    assert report.count == 0
    assert report.brier_score is None
    assert report.log_loss is None
    assert report.expected_calibration_error is None
    assert report.development_only is True
    assert report.validated_for_high_stakes_use is False


def test_perfect_binary_forecasts_have_zero_brier() -> None:
    report = evaluate_calibration(
        [
            CalibrationPoint(0.0, False),
            CalibrationPoint(1.0, True),
        ]
    )
    assert report.count == 2
    assert report.brier_score == 0.0
    assert report.expected_calibration_error == 0.0


def test_brier_penalizes_wrong_confident_forecasts() -> None:
    good = evaluate_calibration(
        [
            CalibrationPoint(0.9, True),
            CalibrationPoint(0.1, False),
        ]
    )
    bad = evaluate_calibration(
        [
            CalibrationPoint(0.9, False),
            CalibrationPoint(0.1, True),
        ]
    )
    assert good.brier_score is not None
    assert bad.brier_score is not None
    assert good.brier_score < bad.brier_score


def test_probability_bounds_are_enforced() -> None:
    with pytest.raises(ValueError):
        evaluate_calibration(
            [CalibrationPoint(1.01, True)]
        )


def test_bin_bounds_are_enforced() -> None:
    with pytest.raises(ValueError):
        evaluate_calibration([], bins=1)
