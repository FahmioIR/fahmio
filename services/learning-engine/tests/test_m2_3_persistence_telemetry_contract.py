from __future__ import annotations

import json
from pathlib import Path

import pytest

from ai_learning_twin_learning_engine.persistence_contract import (
    AppendEvidenceCommand,
    PERSISTENCE_CONTRACT_VERSION,
    SessionSnapshot,
    production_persistence_requirements,
)
from ai_learning_twin_learning_engine.telemetry import (
    TELEMETRY_SCHEMA_VERSION,
    DiagnosticTelemetryEvent,
    canonical_event_sha256,
    validate_telemetry_payload,
)


REPO_ROOT = Path(__file__).resolve().parents[3]
CONTRACT_PATH = (
    REPO_ROOT
    / "data"
    / "contracts"
    / "m2"
    / "diagnostic-telemetry-contract-v1.json"
)


def sample_event() -> dict:
    return {
        "schema_version": TELEMETRY_SCHEMA_VERSION,
        "event_id": "evt_1234567890abcdef",
        "idempotency_key": "idem_1234567890abcdef",
        "learner_pseudonym": "lrn_1234567890abcdef",
        "session_pseudonym": "ses_1234567890abcdef",
        "sequence_no": 1,
        "diagnostic_id": "IR-MATH-G8-DIAG-CH01-001",
        "skill_ids": ["IR-MATH-G8-SKILL-001"],
        "selected_option_index": 2,
        "correct": True,
        "predicted_correct_probability": 0.55,
        "algorithm_version": "m2-bkt-info-gain-0.1",
        "occurred_at": "2026-08-15T12:00:00+00:00",
        "source": "diagnostic_engine",
        "synthetic": False,
        "high_stakes_eligible": False,
    }


def test_committed_contract_matches_runtime_versions() -> None:
    contract = json.loads(
        CONTRACT_PATH.read_text(encoding="utf-8")
    )

    assert contract["schema_version"] == TELEMETRY_SCHEMA_VERSION
    assert (
        contract["persistence_contract_version"]
        == PERSISTENCE_CONTRACT_VERSION
    )
    assert contract["direct_pii_allowed"] is False
    assert contract["high_stakes_eligible"] is False
    assert contract["idempotency_required"] is True
    assert contract["optimistic_concurrency_required"] is True
    assert contract["atomic_event_and_snapshot_write_required"] is True


def test_production_requirements_are_fail_closed() -> None:
    requirements = production_persistence_requirements()

    assert requirements.optimistic_concurrency_required is True
    assert requirements.idempotency_required is True
    assert requirements.append_only_evidence_required is True
    assert (
        requirements.atomic_event_and_snapshot_write_required
        is True
    )
    assert requirements.encrypted_at_rest_required is True
    assert requirements.encrypted_in_transit_required is True
    assert requirements.direct_pii_storage_prohibited is True
    assert requirements.production_migration_required is True


def test_event_accepts_only_opaque_pseudonyms() -> None:
    event = DiagnosticTelemetryEvent.model_validate(
        sample_event()
    )

    assert event.learner_pseudonym.startswith("lrn_")
    assert event.session_pseudonym.startswith("ses_")

    invalid = sample_event()
    invalid["learner_pseudonym"] = "amotef@gmail.com"

    with pytest.raises(ValueError):
        DiagnosticTelemetryEvent.model_validate(invalid)


def test_direct_pii_fields_are_rejected_recursively() -> None:
    payload = sample_event()
    payload["metadata"] = {
        "email": "should-never-be-here@example.com"
    }

    with pytest.raises(ValueError):
        validate_telemetry_payload(payload)


def test_canonical_event_hash_is_deterministic() -> None:
    event = validate_telemetry_payload(sample_event())

    first = canonical_event_sha256(event)
    second = canonical_event_sha256(event)

    assert first == second
    assert len(first) == 64


def test_high_stakes_flag_cannot_be_true() -> None:
    payload = sample_event()
    payload["high_stakes_eligible"] = True

    with pytest.raises(ValueError):
        validate_telemetry_payload(payload)


def test_append_command_requires_expected_version_and_idempotency() -> None:
    snapshot = SessionSnapshot(
        session_id="session-1",
        learner_pseudonym="lrn_1234567890abcdef",
        version=3,
        status="active",
        answered_item_ids=["diag-1"],
        mastery_json="{}",
        algorithm_version="m2-bkt-info-gain-0.1",
        updated_at="2026-08-15T12:00:00+00:00",
    )

    command = AppendEvidenceCommand(
        session_id="session-1",
        expected_version=3,
        idempotency_key="idem_1234567890abcdef",
        event_json="{}",
        next_snapshot=snapshot,
    )

    assert command.expected_version == 3
    assert len(command.idempotency_key) >= 16
