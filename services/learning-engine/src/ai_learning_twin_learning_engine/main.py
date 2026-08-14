from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(
    title="AI Learning Twin — Learning Engine",
    version="0.1.0",
)


class MasteryRequest(BaseModel):
    student_id: str = Field(min_length=1)
    skill_id: str = Field(min_length=1)
    correct: bool
    prior_probability: float = Field(default=0.5, ge=0.0, le=1.0)


class MasteryResponse(BaseModel):
    student_id: str
    skill_id: str
    probability: float
    confidence: float
    label: Literal["NOT_STARTED", "LEARNING", "AT_RISK", "MASTERED"]
    algorithm_version: str


def baseline_update(prior: float, correct: bool) -> tuple[float, float, str]:
    """
    M0 placeholder.

    This is intentionally simple and auditable. M2 replaces it with a calibrated
    mastery estimator (BKT baseline, then item-calibrated models after evidence).
    """
    delta = 0.12 if correct else -0.16
    probability = max(0.0, min(1.0, prior + delta))
    confidence = 0.25

    if probability >= 0.85:
        label = "MASTERED"
    elif probability < 0.35:
        label = "AT_RISK"
    else:
        label = "LEARNING"

    return probability, confidence, label


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/mastery/estimate", response_model=MasteryResponse)
def estimate_mastery(request: MasteryRequest) -> MasteryResponse:
    probability, confidence, label = baseline_update(
        request.prior_probability,
        request.correct,
    )

    return MasteryResponse(
        student_id=request.student_id,
        skill_id=request.skill_id,
        probability=probability,
        confidence=confidence,
        label=label,
        algorithm_version="m0-baseline-0.1",
    )
