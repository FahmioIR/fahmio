from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable

from pydantic import BaseModel


@dataclass(frozen=True)
class CalibrationPoint:
    predicted_probability: float
    outcome: bool


class CalibrationReport(BaseModel):
    count: int
    brier_score: float | None
    log_loss: float | None
    expected_calibration_error: float | None
    bins: int
    development_only: bool = True
    validated_for_high_stakes_use: bool = False
    metric_version: str = "m2-calibration-0.1"


def _validate_probability(value: float) -> float:
    if not 0.0 <= value <= 1.0:
        raise ValueError("predicted_probability must be between 0 and 1")
    return value


def evaluate_calibration(
    points: Iterable[CalibrationPoint],
    *,
    bins: int = 10,
) -> CalibrationReport:
    if bins < 2 or bins > 50:
        raise ValueError("bins must be between 2 and 50")

    rows = list(points)
    if not rows:
        return CalibrationReport(
            count=0,
            brier_score=None,
            log_loss=None,
            expected_calibration_error=None,
            bins=bins,
        )

    normalized: list[tuple[float, float]] = []
    for point in rows:
        probability = _validate_probability(
            float(point.predicted_probability)
        )
        outcome = 1.0 if bool(point.outcome) else 0.0
        normalized.append((probability, outcome))

    count = len(normalized)

    brier = sum(
        (probability - outcome) ** 2
        for probability, outcome in normalized
    ) / count

    epsilon = 1e-9
    log_loss = -sum(
        outcome * math.log(max(epsilon, min(1.0 - epsilon, probability)))
        + (1.0 - outcome)
        * math.log(max(epsilon, min(1.0 - epsilon, 1.0 - probability)))
        for probability, outcome in normalized
    ) / count

    bucket_rows: list[list[tuple[float, float]]] = [
        [] for _ in range(bins)
    ]

    for probability, outcome in normalized:
        index = min(bins - 1, int(probability * bins))
        bucket_rows[index].append((probability, outcome))

    ece = 0.0
    for bucket in bucket_rows:
        if not bucket:
            continue

        bucket_count = len(bucket)
        mean_probability = sum(row[0] for row in bucket) / bucket_count
        mean_outcome = sum(row[1] for row in bucket) / bucket_count
        ece += (bucket_count / count) * abs(
            mean_probability - mean_outcome
        )

    return CalibrationReport(
        count=count,
        brier_score=round(brier, 6),
        log_loss=round(log_loss, 6),
        expected_calibration_error=round(ece, 6),
        bins=bins,
    )
