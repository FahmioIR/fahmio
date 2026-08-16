from __future__ import annotations

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

POLICY_VERSION = "m4-socratic-tutor-0.1"


class SocraticTutorRequest(BaseModel):
    session_id: str = Field(min_length=8, max_length=120)
    target_skill_id: str = Field(min_length=3, max_length=120)
    practice_item_id: str | None = Field(default=None, max_length=120)
    learner_message: str = Field(min_length=1, max_length=1200)
    evidence_correct: bool | None = None
    misconception_ids: list[str] = Field(default_factory=list, max_length=8)
    hint_level: Literal[0, 1, 2, 3] = 0
    mastery_probability: float = Field(default=0.5, ge=0.0, le=1.0)
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    synthetic: Literal[True] = True


class SocraticTutorResponse(BaseModel):
    policy_version: str
    mode: Literal[
        "probe",
        "misconception_probe",
        "hint",
        "reflection",
        "transfer",
    ]
    tutor_message_fa: str
    next_prompt_type: str
    answer_revealed: Literal[False] = False
    synthetic: Literal[True] = True
    production_eligible: Literal[False] = False
    high_stakes_eligible: Literal[False] = False
    llm_provider: Literal["none"] = "none"


def _choose_response(request: SocraticTutorRequest) -> SocraticTutorResponse:
    if request.hint_level >= 3:
        return SocraticTutorResponse(
            policy_version=POLICY_VERSION,
            mode="hint",
            tutor_message_fa=(
                "مسئله را به سه بخش تقسیم کن: داده‌های معلوم، چیزی که باید پیدا شود، "
                "و رابطه‌ای که این دو را به هم وصل می‌کند. حالا فقط همان رابطه را نام ببر."
            ),
            next_prompt_type="identify_relation",
        )

    if request.hint_level == 2:
        return SocraticTutorResponse(
            policy_version=POLICY_VERSION,
            mode="hint",
            tutor_message_fa=(
                "قبل از محاسبه، بگو کدام داده‌ها واقعاً برای این سؤال لازم‌اند و چرا. "
                "بعد یک قدم کوچک بعدی پیشنهاد کن."
            ),
            next_prompt_type="select_relevant_data",
        )

    if request.hint_level == 1:
        return SocraticTutorResponse(
            policy_version=POLICY_VERSION,
            mode="hint",
            tutor_message_fa=(
                "به اولین قدمت برگرد. چه چیزی را می‌دانی و چه چیزی هنوز مجهول است؟ "
                "فقط قدم بعدی را توضیح بده، نه جواب نهایی را."
            ),
            next_prompt_type="next_step",
        )

    if request.evidence_correct is False and request.misconception_ids:
        return SocraticTutorResponse(
            policy_version=POLICY_VERSION,
            mode="misconception_probe",
            tutor_message_fa=(
                "در استدلالت یک فرض مهم وجود دارد. اگر آن فرض برعکس باشد، "
                "کدام مرحله‌ی راه‌حل تغییر می‌کند؟ دلیلش را با یک مثال کوچک توضیح بده."
            ),
            next_prompt_type="challenge_assumption",
        )

    if request.evidence_correct is False:
        return SocraticTutorResponse(
            policy_version=POLICY_VERSION,
            mode="probe",
            tutor_message_fa=(
                "اولین قدمی را که انجام دادی با زبان خودت توضیح بده. "
                "چه نشانه‌ای داری که همان قدم برای این مسئله مناسب است؟"
            ),
            next_prompt_type="explain_first_step",
        )

    if request.evidence_correct is True and request.mastery_probability >= 0.8:
        return SocraticTutorResponse(
            policy_version=POLICY_VERSION,
            mode="transfer",
            tutor_message_fa=(
                "اگر یکی از داده‌های مسئله تغییر کند، کدام بخش روش تو ثابت می‌ماند "
                "و کدام بخش باید عوض شود؟ بدون حل کامل، تفاوت را توضیح بده."
            ),
            next_prompt_type="transfer_variation",
        )

    if request.evidence_correct is True:
        return SocraticTutorResponse(
            policy_version=POLICY_VERSION,
            mode="reflection",
            tutor_message_fa=(
                "چطور مطمئن شدی روش تو فقط به جواب درست نرسیده، بلکه دلیلش هم درست است؟ "
                "یک راه برای بررسی پاسخ پیشنهاد کن."
            ),
            next_prompt_type="self_check",
        )

    return SocraticTutorResponse(
        policy_version=POLICY_VERSION,
        mode="probe",
        tutor_message_fa=(
            "قبل از اینکه سراغ جواب برویم، مسئله از تو دقیقاً چه چیزی می‌خواهد؟ "
            "آن را با یک جمله‌ی کوتاه و با زبان خودت بازگو کن."
        ),
        next_prompt_type="restate_goal",
    )


def create_socratic_tutor_router() -> APIRouter:
    router = APIRouter(prefix="/v1/socratic-tutor", tags=["socratic-tutor"])

    @router.post("/respond", response_model=SocraticTutorResponse)
    def respond(request: SocraticTutorRequest) -> SocraticTutorResponse:
        return _choose_response(request)

    return router
