from __future__ import annotations

import hashlib
import json
import re
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


TELEMETRY_SCHEMA_VERSION = "m2-diagnostic-telemetry-0.1"

PSEUDONYM_PATTERN = re.compile(
    r"^(lrn|ses)_[A-Za-z0-9_-]{16,96}$"
)

DIRECT_PII_FIELD_NAMES = {
    "name",
    "full_name",
    "first_name",
    "last_name",
    "email",
    "email_address",
    "phone",
    "phone_number",
    "mobile",
    "address",
    "postal_address",
    "national_id",
    "national_code",
    "birthdate",
    "date_of_birth",
}


class DiagnosticTelemetryEvent(BaseModel):
    schema_version: Literal[
        "m2-diagnostic-telemetry-0.1"
    ] = TELEMETRY_SCHEMA_VERSION

    event_id: str = Field(min_length=16, max_length=128)
    idempotency_key: str = Field(min_length=16, max_length=128)

    learner_pseudonym: str = Field(min_length=20, max_length=100)
    session_pseudonym: str = Field(min_length=20, max_length=100)

    sequence_no: int = Field(ge=1)
    diagnostic_id: str = Field(min_length=1)
    skill_ids: list[str] = Field(min_length=1)

    selected_option_index: int = Field(ge=0)
    correct: bool
    predicted_correct_probability: float = Field(ge=0.0, le=1.0)

    algorithm_version: str = Field(min_length=1)
    occurred_at: str = Field(min_length=1)

    source: Literal["diagnostic_engine"] = "diagnostic_engine"
    synthetic: bool = False
    high_stakes_eligible: Literal[False] = False

    @field_validator(
        "learner_pseudonym",
        "session_pseudonym",
    )
    @classmethod
    def validate_pseudonym(
        cls,
        value: str,
    ) -> str:
        if not PSEUDONYM_PATTERN.fullmatch(value):
            raise ValueError(
                "pseudonym must use the approved opaque lrn_/ses_ format"
            )
        return value


def canonical_event_sha256(
    event: DiagnosticTelemetryEvent,
) -> str:
    payload = json.dumps(
        event.model_dump(mode="json"),
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return hashlib.sha256(payload).hexdigest().upper()


def assert_no_direct_pii_fields(
    payload: Any,
    *,
    path: str = "$",
) -> None:
    if isinstance(payload, dict):
        for key, value in payload.items():
            normalized = str(key).strip().lower()
            if normalized in DIRECT_PII_FIELD_NAMES:
                raise ValueError(
                    f"direct PII field prohibited at {path}.{key}"
                )
            assert_no_direct_pii_fields(
                value,
                path=f"{path}.{key}",
            )
        return

    if isinstance(payload, list):
        for index, value in enumerate(payload):
            assert_no_direct_pii_fields(
                value,
                path=f"{path}[{index}]",
            )


def validate_telemetry_payload(
    payload: dict[str, Any],
) -> DiagnosticTelemetryEvent:
    assert_no_direct_pii_fields(payload)
    return DiagnosticTelemetryEvent.model_validate(payload)
