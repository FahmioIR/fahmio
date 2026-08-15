from __future__ import annotations

import json
import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

ALGORITHM_VERSION = "m2-bkt-info-gain-0.1"
DEFAULT_GUESS = 0.20
DEFAULT_SLIP = 0.10
DEFAULT_LEARN = 0.08


class MasteryBelief(BaseModel):
    probability: float = Field(default=0.5, ge=0.0, le=1.0)
    evidence_count: int = Field(default=0, ge=0)


class BktUpdateRequest(BaseModel):
    prior_probability: float = Field(ge=0.0, le=1.0)
    correct: bool
    evidence_count: int = Field(default=0, ge=0)
    guess: float = Field(default=DEFAULT_GUESS, ge=0.0, lt=1.0)
    slip: float = Field(default=DEFAULT_SLIP, ge=0.0, lt=1.0)
    learn: float = Field(default=DEFAULT_LEARN, ge=0.0, lt=1.0)


class BktUpdateResponse(BaseModel):
    probability: float
    confidence: float
    evidence_count: int
    label: Literal["NOT_STARTED", "LEARNING", "AT_RISK", "MASTERED"]
    algorithm_version: str


class DiagnosticNextRequest(BaseModel):
    student_id: str = Field(min_length=1)
    answered_item_ids: list[str] = Field(default_factory=list)
    mastery: dict[str, MasteryBelief] = Field(default_factory=dict)
    target_chapter_ids: list[str] = Field(default_factory=list)
    max_items: int = Field(default=20, ge=1, le=98)


class DiagnosticPublicItem(BaseModel):
    id: str
    skill_ids: list[str]
    prompt_fa: str
    options_fa: list[str]
    chapter_ids: list[str]
    selection_score: float


class DiagnosticNextResponse(BaseModel):
    student_id: str
    stopped: bool
    stop_reason: str | None
    item: DiagnosticPublicItem | None
    answered_count: int
    algorithm_version: str
    development_only: bool
    production_eligible: bool
    content_review_status: str


class DiagnosticAnswerRequest(DiagnosticNextRequest):
    item_id: str = Field(min_length=1)
    selected_option_index: int = Field(ge=0)


class DiagnosticAnswerResponse(BaseModel):
    student_id: str
    item_id: str
    correct: bool
    updated_mastery: dict[str, MasteryBelief]
    next: DiagnosticNextResponse
    algorithm_version: str


class DiagnosticMetadataResponse(BaseModel):
    skill_count: int
    diagnostic_count: int
    accepted_skill_count: int
    accepted_diagnostic_count: int
    content_review_status: str
    development_only: bool
    production_eligible: bool
    algorithm_version: str


@dataclass(frozen=True)
class CurriculumBundle:
    skills_by_id: dict[str, dict]
    diagnostics_by_id: dict[str, dict]
    diagnostics: tuple[dict, ...]
    accepted_skill_count: int
    accepted_diagnostic_count: int


def default_curriculum_root() -> Path:
    return (
        Path(__file__).resolve().parents[4]
        / "data"
        / "curriculum"
        / "ir"
        / "math"
        / "g8"
    )


@lru_cache(maxsize=8)
def load_curriculum(root_text: str) -> CurriculumBundle:
    root = Path(root_text).resolve()
    skills_doc = json.loads((root / "skills.json").read_text(encoding="utf-8"))
    manifest = json.loads(
        (root / "teacher-review-manifest.json").read_text(encoding="utf-8")
    )

    diagnostics: list[dict] = []
    for name in (
        "diagnostics-ch01.json",
        "diagnostics-ch02-ch03.json",
        "diagnostics-ch04-ch06.json",
    ):
        doc = json.loads((root / name).read_text(encoding="utf-8"))
        diagnostics.extend(doc["diagnostics"])

    skills_by_id = {item["id"]: item for item in skills_doc["skills"]}
    diagnostics_by_id = {item["id"]: item for item in diagnostics}

    return CurriculumBundle(
        skills_by_id=skills_by_id,
        diagnostics_by_id=diagnostics_by_id,
        diagnostics=tuple(diagnostics),
        accepted_skill_count=int(manifest["accepted_skill_count"]),
        accepted_diagnostic_count=int(manifest["accepted_diagnostic_count"]),
    )


def confidence_from_evidence(evidence_count: int) -> float:
    if evidence_count <= 0:
        return 0.0
    return round(min(0.95, 1.0 - math.exp(-evidence_count / 3.0)), 6)


def mastery_label(
    probability: float,
    evidence_count: int,
) -> Literal["NOT_STARTED", "LEARNING", "AT_RISK", "MASTERED"]:
    if evidence_count == 0:
        return "NOT_STARTED"
    if probability >= 0.85:
        return "MASTERED"
    if probability < 0.35:
        return "AT_RISK"
    return "LEARNING"


def bkt_update(
    prior: float,
    correct: bool,
    *,
    guess: float = DEFAULT_GUESS,
    slip: float = DEFAULT_SLIP,
    learn: float = DEFAULT_LEARN,
) -> float:
    if not 0.0 <= prior <= 1.0:
        raise ValueError("prior must be between 0 and 1")
    if not 0.0 <= guess < 1.0:
        raise ValueError("guess must be between 0 and 1")
    if not 0.0 <= slip < 1.0:
        raise ValueError("slip must be between 0 and 1")
    if not 0.0 <= learn < 1.0:
        raise ValueError("learn must be between 0 and 1")

    if correct:
        numerator = prior * (1.0 - slip)
        denominator = numerator + ((1.0 - prior) * guess)
    else:
        numerator = prior * slip
        denominator = numerator + ((1.0 - prior) * (1.0 - guess))

    posterior = prior if denominator == 0 else numerator / denominator
    after_learning = posterior + ((1.0 - posterior) * learn)
    return round(max(0.0, min(1.0, after_learning)), 6)


def _belief_for(
    mastery: dict[str, MasteryBelief],
    skill_id: str,
) -> MasteryBelief:
    return mastery.get(skill_id, MasteryBelief())


def _chapter_ids(bundle: CurriculumBundle, diagnostic: dict) -> list[str]:
    chapter_ids = {
        bundle.skills_by_id[skill_id]["chapter_id"]
        for skill_id in diagnostic["skill_ids"]
        if skill_id in bundle.skills_by_id
    }
    return sorted(chapter_ids)


def _prerequisite_readiness(
    bundle: CurriculumBundle,
    mastery: dict[str, MasteryBelief],
    skill_id: str,
) -> float:
    skill = bundle.skills_by_id.get(skill_id)
    if not skill:
        return 0.5

    prerequisite_ids = list(skill.get("prerequisite_ids", []))
    if not prerequisite_ids:
        return 1.0

    values = [
        _belief_for(mastery, prerequisite_id).probability
        for prerequisite_id in prerequisite_ids
    ]
    return sum(values) / len(values)


def information_value(
    bundle: CurriculumBundle,
    diagnostic: dict,
    mastery: dict[str, MasteryBelief],
) -> float:
    skill_scores: list[float] = []

    for skill_id in diagnostic["skill_ids"]:
        belief = _belief_for(mastery, skill_id)
        uncertainty = 4.0 * belief.probability * (1.0 - belief.probability)
        unseen_bonus = 0.15 if belief.evidence_count == 0 else 0.0
        readiness = _prerequisite_readiness(bundle, mastery, skill_id)
        score = uncertainty + unseen_bonus + (0.10 * readiness)
        skill_scores.append(score)

    if not skill_scores:
        return 0.0

    return round(sum(skill_scores) / len(skill_scores), 6)


def _content_status(bundle: CurriculumBundle) -> tuple[str, bool, bool]:
    production_eligible = (
        bundle.accepted_skill_count > 0
        and bundle.accepted_diagnostic_count > 0
    )
    development_only = not production_eligible
    status = (
        "accepted_for_production"
        if production_eligible
        else "teacher_review_pending_development_only"
    )
    return status, development_only, production_eligible


def select_next(
    bundle: CurriculumBundle,
    request: DiagnosticNextRequest,
) -> DiagnosticNextResponse:
    status, development_only, production_eligible = _content_status(bundle)
    answered = set(request.answered_item_ids)

    if len(answered) >= request.max_items:
        return DiagnosticNextResponse(
            student_id=request.student_id,
            stopped=True,
            stop_reason="max_items_reached",
            item=None,
            answered_count=len(answered),
            algorithm_version=ALGORITHM_VERSION,
            development_only=development_only,
            production_eligible=production_eligible,
            content_review_status=status,
        )

    target_chapters = set(request.target_chapter_ids)
    candidates: list[tuple[float, str, dict, list[str]]] = []

    for diagnostic in bundle.diagnostics:
        if diagnostic["id"] in answered:
            continue

        chapter_ids = _chapter_ids(bundle, diagnostic)
        if target_chapters and not target_chapters.intersection(chapter_ids):
            continue

        score = information_value(bundle, diagnostic, request.mastery)
        candidates.append((score, diagnostic["id"], diagnostic, chapter_ids))

    if not candidates:
        return DiagnosticNextResponse(
            student_id=request.student_id,
            stopped=True,
            stop_reason="coverage_exhausted",
            item=None,
            answered_count=len(answered),
            algorithm_version=ALGORITHM_VERSION,
            development_only=development_only,
            production_eligible=production_eligible,
            content_review_status=status,
        )

    candidates.sort(key=lambda row: (-row[0], row[1]))
    score, _, diagnostic, chapter_ids = candidates[0]

    item = DiagnosticPublicItem(
        id=diagnostic["id"],
        skill_ids=list(diagnostic["skill_ids"]),
        prompt_fa=diagnostic["prompt_fa"],
        options_fa=list(diagnostic["options_fa"]),
        chapter_ids=chapter_ids,
        selection_score=score,
    )

    return DiagnosticNextResponse(
        student_id=request.student_id,
        stopped=False,
        stop_reason=None,
        item=item,
        answered_count=len(answered),
        algorithm_version=ALGORITHM_VERSION,
        development_only=development_only,
        production_eligible=production_eligible,
        content_review_status=status,
    )


def create_diagnostic_engine_router(
    curriculum_root: Path | None = None,
) -> APIRouter:
    root = (curriculum_root or default_curriculum_root()).resolve()
    bundle = load_curriculum(str(root))

    router = APIRouter(prefix="/v2", tags=["m2-diagnostic-engine"])

    @router.get(
        "/diagnostic/metadata",
        response_model=DiagnosticMetadataResponse,
    )
    def diagnostic_metadata() -> DiagnosticMetadataResponse:
        status, development_only, production_eligible = _content_status(bundle)
        return DiagnosticMetadataResponse(
            skill_count=len(bundle.skills_by_id),
            diagnostic_count=len(bundle.diagnostics),
            accepted_skill_count=bundle.accepted_skill_count,
            accepted_diagnostic_count=bundle.accepted_diagnostic_count,
            content_review_status=status,
            development_only=development_only,
            production_eligible=production_eligible,
            algorithm_version=ALGORITHM_VERSION,
        )

    @router.post(
        "/mastery/bkt/update",
        response_model=BktUpdateResponse,
    )
    def mastery_bkt_update(request: BktUpdateRequest) -> BktUpdateResponse:
        probability = bkt_update(
            request.prior_probability,
            request.correct,
            guess=request.guess,
            slip=request.slip,
            learn=request.learn,
        )
        next_count = request.evidence_count + 1
        return BktUpdateResponse(
            probability=probability,
            confidence=confidence_from_evidence(next_count),
            evidence_count=next_count,
            label=mastery_label(probability, next_count),
            algorithm_version=ALGORITHM_VERSION,
        )

    @router.post(
        "/diagnostic/next",
        response_model=DiagnosticNextResponse,
    )
    def diagnostic_next(
        request: DiagnosticNextRequest,
    ) -> DiagnosticNextResponse:
        return select_next(bundle, request)

    @router.post(
        "/diagnostic/answer",
        response_model=DiagnosticAnswerResponse,
    )
    def diagnostic_answer(
        request: DiagnosticAnswerRequest,
    ) -> DiagnosticAnswerResponse:
        diagnostic = bundle.diagnostics_by_id.get(request.item_id)
        if diagnostic is None:
            raise HTTPException(status_code=404, detail="Unknown diagnostic item.")

        options = list(diagnostic["options_fa"])
        if request.selected_option_index >= len(options):
            raise HTTPException(
                status_code=422,
                detail="selected_option_index is outside the item options.",
            )

        correct = (
            request.selected_option_index
            == int(diagnostic["correct_option_index"])
        )

        updated_mastery = {
            skill_id: belief.model_copy(deep=True)
            for skill_id, belief in request.mastery.items()
        }

        for skill_id in diagnostic["skill_ids"]:
            prior = _belief_for(updated_mastery, skill_id)
            probability = bkt_update(prior.probability, correct)
            updated_mastery[skill_id] = MasteryBelief(
                probability=probability,
                evidence_count=prior.evidence_count + 1,
            )

        answered = list(dict.fromkeys(
            [*request.answered_item_ids, request.item_id]
        ))

        next_request = DiagnosticNextRequest(
            student_id=request.student_id,
            answered_item_ids=answered,
            mastery=updated_mastery,
            target_chapter_ids=request.target_chapter_ids,
            max_items=request.max_items,
        )

        return DiagnosticAnswerResponse(
            student_id=request.student_id,
            item_id=request.item_id,
            correct=correct,
            updated_mastery=updated_mastery,
            next=select_next(bundle, next_request),
            algorithm_version=ALGORITHM_VERSION,
        )

    return router
