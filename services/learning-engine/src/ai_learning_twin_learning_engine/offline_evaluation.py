from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from ai_learning_twin_learning_engine.calibration import (
    CalibrationPoint,
    CalibrationReport,
    evaluate_calibration,
)
from ai_learning_twin_learning_engine.diagnostic_engine import (
    ALGORITHM_VERSION,
    DEFAULT_GUESS,
    DEFAULT_SLIP,
    DiagnosticNextRequest,
    MasteryBelief,
    bkt_update,
    load_curriculum,
    select_next,
)

OFFLINE_BENCHMARK_VERSION = "m2-offline-benchmark-0.1"


class ReplayScenario(BaseModel):
    scenario_id: str = Field(min_length=1)
    student_id: str = Field(min_length=1)
    target_chapter_ids: list[str] = Field(default_factory=list)
    answer_pattern: list[bool] = Field(min_length=1, max_length=98)


class SyntheticCohortFixture(BaseModel):
    schema_version: str
    synthetic_only: bool
    must_not_be_used_as_human_evidence: bool
    scenarios: list[ReplayScenario] = Field(min_length=1)


class ReplayEvent(BaseModel):
    sequence_no: int
    diagnostic_id: str
    skill_ids: list[str]
    chapter_ids: list[str]
    predicted_correct_probability: float
    outcome: bool
    mastery_before: dict[str, MasteryBelief]
    mastery_after: dict[str, MasteryBelief]


class ReplayScenarioResult(BaseModel):
    scenario_id: str
    student_id: str
    answered_count: int
    events: list[ReplayEvent]
    calibration: CalibrationReport
    canonical_event_sha256: str
    algorithm_version: str
    benchmark_version: str


class CohortBenchmarkReport(BaseModel):
    schema_version: str
    synthetic_only: bool
    must_not_be_used_as_human_evidence: bool
    scenario_count: int
    event_count: int
    diagnostic_coverage_count: int
    chapter_coverage: list[str]
    scenario_results: list[ReplayScenarioResult]
    aggregate_calibration: CalibrationReport
    canonical_report_sha256: str
    algorithm_version: str
    benchmark_version: str
    development_only: bool = True
    validated_for_high_stakes_use: bool = False


def load_synthetic_fixture(path: Path) -> SyntheticCohortFixture:
    fixture = SyntheticCohortFixture.model_validate_json(
        path.read_text(encoding="utf-8")
    )
    if not fixture.synthetic_only:
        raise ValueError("Offline benchmark fixture must be synthetic_only=true.")
    if not fixture.must_not_be_used_as_human_evidence:
        raise ValueError(
            "Offline benchmark fixture must explicitly prohibit human-evidence use."
        )
    return fixture


def _predicted_correct_probability(
    mastery: dict[str, MasteryBelief],
    skill_ids: list[str],
) -> float:
    if not skill_ids:
        mastery_probability = 0.5
    else:
        mastery_probability = sum(
            mastery.get(skill_id, MasteryBelief()).probability
            for skill_id in skill_ids
        ) / len(skill_ids)

    probability = (
        mastery_probability * (1.0 - DEFAULT_SLIP)
        + (1.0 - mastery_probability) * DEFAULT_GUESS
    )
    return round(max(0.0, min(1.0, probability)), 6)


def _canonical_sha256(payload: Any) -> str:
    encoded = json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest().upper()


def _chapter_ids(bundle: Any, diagnostic: dict) -> list[str]:
    return sorted(
        {
            bundle.skills_by_id[skill_id]["chapter_id"]
            for skill_id in diagnostic["skill_ids"]
            if skill_id in bundle.skills_by_id
        }
    )


def replay_scenario(
    bundle: Any,
    scenario: ReplayScenario,
) -> ReplayScenarioResult:
    mastery: dict[str, MasteryBelief] = {}
    answered_item_ids: list[str] = []
    events: list[ReplayEvent] = []

    for sequence_no, outcome in enumerate(
        scenario.answer_pattern,
        start=1,
    ):
        request = DiagnosticNextRequest(
            student_id=scenario.student_id,
            answered_item_ids=answered_item_ids,
            mastery=mastery,
            target_chapter_ids=scenario.target_chapter_ids,
            max_items=len(scenario.answer_pattern),
        )
        next_result = select_next(bundle, request)

        if next_result.stopped or next_result.item is None:
            break

        diagnostic = bundle.diagnostics_by_id[next_result.item.id]
        skill_ids = list(diagnostic["skill_ids"])
        prior_mastery = {
            skill_id: belief.model_copy(deep=True)
            for skill_id, belief in mastery.items()
        }

        predicted_probability = _predicted_correct_probability(
            prior_mastery,
            skill_ids,
        )

        updated_mastery = {
            skill_id: belief.model_copy(deep=True)
            for skill_id, belief in mastery.items()
        }

        for skill_id in skill_ids:
            prior = updated_mastery.get(
                skill_id,
                MasteryBelief(),
            )
            updated_mastery[skill_id] = MasteryBelief(
                probability=bkt_update(
                    prior.probability,
                    bool(outcome),
                ),
                evidence_count=prior.evidence_count + 1,
            )

        answered_item_ids.append(diagnostic["id"])
        mastery = updated_mastery

        events.append(
            ReplayEvent(
                sequence_no=sequence_no,
                diagnostic_id=diagnostic["id"],
                skill_ids=skill_ids,
                chapter_ids=_chapter_ids(bundle, diagnostic),
                predicted_correct_probability=predicted_probability,
                outcome=bool(outcome),
                mastery_before=prior_mastery,
                mastery_after=updated_mastery,
            )
        )

    calibration = evaluate_calibration(
        CalibrationPoint(
            predicted_probability=event.predicted_correct_probability,
            outcome=event.outcome,
        )
        for event in events
    )

    canonical_events = [
        event.model_dump(mode="json")
        for event in events
    ]

    return ReplayScenarioResult(
        scenario_id=scenario.scenario_id,
        student_id=scenario.student_id,
        answered_count=len(events),
        events=events,
        calibration=calibration,
        canonical_event_sha256=_canonical_sha256(canonical_events),
        algorithm_version=ALGORITHM_VERSION,
        benchmark_version=OFFLINE_BENCHMARK_VERSION,
    )


def run_cohort_benchmark(
    curriculum_root: Path,
    fixture: SyntheticCohortFixture,
) -> CohortBenchmarkReport:
    bundle = load_curriculum(str(curriculum_root.resolve()))

    results = [
        replay_scenario(bundle, scenario)
        for scenario in fixture.scenarios
    ]

    all_events = [
        event
        for result in results
        for event in result.events
    ]

    aggregate = evaluate_calibration(
        CalibrationPoint(
            predicted_probability=event.predicted_correct_probability,
            outcome=event.outcome,
        )
        for event in all_events
    )

    diagnostic_ids = {
        event.diagnostic_id
        for event in all_events
    }
    chapter_ids = sorted(
        {
            chapter_id
            for event in all_events
            for chapter_id in event.chapter_ids
        }
    )

    without_hash = {
        "schema_version": "m2-offline-cohort-report-1.0.0",
        "synthetic_only": True,
        "must_not_be_used_as_human_evidence": True,
        "scenario_count": len(results),
        "event_count": len(all_events),
        "diagnostic_coverage_count": len(diagnostic_ids),
        "chapter_coverage": chapter_ids,
        "scenario_results": [
            result.model_dump(mode="json")
            for result in results
        ],
        "aggregate_calibration": aggregate.model_dump(mode="json"),
        "algorithm_version": ALGORITHM_VERSION,
        "benchmark_version": OFFLINE_BENCHMARK_VERSION,
        "development_only": True,
        "validated_for_high_stakes_use": False,
    }

    report_hash = _canonical_sha256(without_hash)

    return CohortBenchmarkReport(
        **without_hash,
        canonical_report_sha256=report_hash,
    )
