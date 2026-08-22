from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from ai_learning_twin_learning_engine.item_bank import (
    ItemBankValidationError,
    validate_item_bank_contract,
    validate_item_bank_coverage,
    validate_item_bank_payload,
)


ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data" / "curriculum" / "ir" / "math" / "g1"


def _load(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def test_grade1_item_bank_contract_and_payload_are_valid() -> None:
    contract = _load("item-bank-contract.json")
    graph = _load("learning-graph.json")
    bank = _load("item-bank.json")
    coverage = _load("item-bank-coverage.json")

    validate_item_bank_contract(contract)
    validate_item_bank_payload(contract=contract, graph=graph, bank=bank)
    validate_item_bank_coverage(graph=graph, bank=bank, coverage=coverage)

    assert len(graph["skills"]) == 25
    assert len(bank["items"]) == 50
    assert sum(item["item_type"] == "diagnostic" for item in bank["items"]) == 25
    assert sum(item["item_type"] == "practice" for item in bank["items"]) == 25
    assert {item["review_state"] for item in bank["items"]} == {"source-aligned"}


def test_final_item_threshold_remains_deferred() -> None:
    contract = _load("item-bank-contract.json")
    thresholds = contract["completion_thresholds"]
    assert thresholds["final_item_count_min"] is None
    assert thresholds["final_item_count_max"] is None


def test_unknown_skill_reference_is_rejected() -> None:
    contract = _load("item-bank-contract.json")
    graph = _load("learning-graph.json")
    bank = _load("item-bank.json")
    broken = copy.deepcopy(bank)
    broken["items"][0]["skill_id"] = "IR-MATH-G1-NOTREAL-999"

    with pytest.raises(ItemBankValidationError, match="unknown skill"):
        validate_item_bank_payload(contract=contract, graph=graph, bank=broken)


def test_unknown_misconception_reference_is_rejected() -> None:
    contract = _load("item-bank-contract.json")
    graph = _load("learning-graph.json")
    bank = _load("item-bank.json")
    broken = copy.deepcopy(bank)
    broken["items"][0]["misconception_ids"] = ["IR-MATH-G1-MIS-999"]

    with pytest.raises(ItemBankValidationError, match="unknown misconception"):
        validate_item_bank_payload(contract=contract, graph=graph, bank=broken)


def test_invalid_single_choice_key_is_rejected() -> None:
    contract = _load("item-bank-contract.json")
    graph = _load("learning-graph.json")
    bank = _load("item-bank.json")
    broken = copy.deepcopy(bank)
    choice = next(item for item in broken["items"] if item["response"]["type"] == "single_choice")
    choice["evaluation"]["correct_option_id"] = "missing"

    with pytest.raises(ItemBankValidationError, match="correct option"):
        validate_item_bank_payload(contract=contract, graph=graph, bank=broken)


def test_forbidden_human_review_state_is_rejected() -> None:
    contract = _load("item-bank-contract.json")
    graph = _load("learning-graph.json")
    bank = _load("item-bank.json")
    broken = copy.deepcopy(bank)
    broken["items"][0]["review_state"] = "accepted"

    with pytest.raises(ItemBankValidationError, match="forbidden review state"):
        validate_item_bank_payload(contract=contract, graph=graph, bank=broken)


def test_missing_practice_evidence_is_rejected() -> None:
    contract = _load("item-bank-contract.json")
    graph = _load("learning-graph.json")
    bank = _load("item-bank.json")
    broken = copy.deepcopy(bank)
    practice = next(item for item in broken["items"] if item["item_type"] == "practice")
    practice["expected_evidence"] = []

    with pytest.raises(ItemBankValidationError, match="practice evidence"):
        validate_item_bank_payload(contract=contract, graph=graph, bank=broken)


def test_coverage_gap_is_rejected() -> None:
    graph = _load("learning-graph.json")
    bank = _load("item-bank.json")
    coverage = _load("item-bank-coverage.json")
    broken = copy.deepcopy(coverage)
    broken["skills"][0]["diagnostic_ids"] = []

    with pytest.raises(ItemBankValidationError, match="diagnostic coverage mismatch"):
        validate_item_bank_coverage(graph=graph, bank=bank, coverage=broken)
