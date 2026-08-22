from __future__ import annotations

import re
from typing import Any


class ItemBankValidationError(ValueError):
    pass


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ItemBankValidationError(message)


def validate_item_bank_contract(contract: dict[str, Any]) -> None:
    _require(contract.get("schema_version") == "1.0.0", "item bank contract schema mismatch")
    _require(contract.get("curriculum_id") == "IR-MATH-G1", "item bank contract curriculum mismatch")
    _require(contract.get("milestone_state") == "item_bank_contract_draft", "item bank contract milestone mismatch")
    thresholds = contract.get("completion_thresholds") or {}
    _require(thresholds.get("final_item_count_min") is None, "final minimum item threshold must remain deferred")
    _require(thresholds.get("final_item_count_max") is None, "final maximum item threshold must remain deferred")
    workflow = contract.get("review_workflow") or {}
    _require(set(workflow.get("allowed_states_for_this_milestone") or []) == {"draft", "source-aligned"}, "item bank allowed review states mismatch")
    _require({"teacher-reviewed", "accepted", "active"}.issubset(set(workflow.get("forbidden_states") or [])), "human review boundary is incomplete")


def validate_item_bank_payload(*, contract: dict[str, Any], graph: dict[str, Any], bank: dict[str, Any]) -> None:
    validate_item_bank_contract(contract)
    _require(bank.get("schema_version") == "1.0.0", "item bank schema mismatch")
    _require(bank.get("curriculum_id") == graph.get("curriculum_id") == contract.get("curriculum_id"), "item bank curriculum mismatch")
    _require(bank.get("milestone_state") == "diagnostic_practice_draft", "item bank milestone mismatch")

    skill_ids = {skill.get("id") for skill in graph.get("skills") or []}
    misconception_ids = {item.get("id") for item in graph.get("misconceptions") or []}
    _require(None not in skill_ids and skill_ids, "learning graph has no valid skills")

    ids = contract.get("ids") or {}
    diagnostic_pattern = re.compile(ids.get("diagnostic_item_pattern") or r"(?!x)x")
    practice_pattern = re.compile(ids.get("practice_item_pattern") or r"(?!x)x")
    required = set(contract.get("required_fields") or [])
    allowed_states = set((contract.get("review_workflow") or {}).get("allowed_states_for_this_milestone") or [])
    supported_response_types = set(contract.get("supported_response_types") or [])

    items = bank.get("items")
    _require(isinstance(items, list) and items, "item bank items must be a non-empty list")
    seen: set[str] = set()

    for item in items:
        item_id = item.get("id")
        _require(isinstance(item_id, str) and item_id not in seen, "duplicate or missing item id")
        seen.add(item_id)
        item_type = item.get("item_type")
        _require(item_type in {"diagnostic", "practice"}, f"{item_id} has invalid item type")
        pattern = diagnostic_pattern if item_type == "diagnostic" else practice_pattern
        _require(bool(pattern.fullmatch(item_id)), f"{item_id} violates id contract")
        _require(required.issubset(item), f"{item_id} missing required fields")
        _require(item.get("skill_id") in skill_ids, f"{item_id} references unknown skill")
        _require(item.get("review_state") in allowed_states, f"{item_id} uses forbidden review state")
        _require((item.get("authorship") or {}).get("type") == "fahmio-authored", f"{item_id} authorship mismatch")
        _require(isinstance(item.get("prompt_fa"), str) and item.get("prompt_fa").strip(), f"{item_id} prompt is empty")

        response = item.get("response") or {}
        evaluation = item.get("evaluation") or {}
        response_type = response.get("type")
        _require(response_type in supported_response_types, f"{item_id} response type is unsupported")
        if response_type == "integer":
            _require(isinstance(evaluation.get("correct_value"), int), f"{item_id} integer evaluation is invalid")
        elif response_type == "single_choice":
            options = response.get("options")
            _require(isinstance(options, list) and len(options) >= 2, f"{item_id} choices are invalid")
            option_ids = {option.get("id") for option in options}
            _require(None not in option_ids and len(option_ids) == len(options), f"{item_id} choice ids are invalid")
            _require(evaluation.get("correct_option_id") in option_ids, f"{item_id} correct option is invalid")
        elif response_type == "ordered_sequence":
            sequence = evaluation.get("correct_sequence")
            _require(isinstance(sequence, list) and len(sequence) >= 2, f"{item_id} ordered sequence is invalid")

        linked_misconceptions = item.get("misconception_ids") or []
        _require(all(value in misconception_ids for value in linked_misconceptions), f"{item_id} references unknown misconception")

        if item_type == "diagnostic":
            _require(isinstance(item.get("purpose_fa"), str) and item.get("purpose_fa").strip(), f"{item_id} diagnostic purpose is required")
        else:
            _require(isinstance(item.get("objective_fa"), str) and item.get("objective_fa").strip(), f"{item_id} practice objective is required")
            _require(item.get("difficulty_band") in {1, 2, 3}, f"{item_id} practice difficulty is invalid")
            _require(bool(item.get("expected_evidence")), f"{item_id} practice evidence is required")


def validate_item_bank_coverage(*, graph: dict[str, Any], bank: dict[str, Any], coverage: dict[str, Any]) -> None:
    skill_ids = {skill.get("id") for skill in graph.get("skills") or []}
    items = bank.get("items") or []
    item_ids = {item.get("id") for item in items}
    items_by_skill: dict[str, dict[str, set[str]]] = {
        skill_id: {"diagnostic": set(), "practice": set()} for skill_id in skill_ids
    }
    for item in items:
        skill_id = item.get("skill_id")
        if skill_id in items_by_skill and item.get("item_type") in {"diagnostic", "practice"}:
            items_by_skill[skill_id][item["item_type"]].add(item["id"])

    rows = coverage.get("skills")
    _require(isinstance(rows, list), "coverage skills must be a list")
    coverage_skill_ids = {row.get("skill_id") for row in rows}
    _require(coverage_skill_ids == skill_ids, "coverage must enumerate every graph skill exactly once")
    _require(len(rows) == len(skill_ids), "coverage contains duplicate skill rows")
    _require(coverage.get("uncovered_skill_ids") == [], "coverage contains uncovered skills")
    _require(coverage.get("orphan_item_ids") == [], "coverage contains orphan items")

    for row in rows:
        skill_id = row["skill_id"]
        diagnostic_ids = set(row.get("diagnostic_ids") or [])
        practice_ids = set(row.get("practice_ids") or [])
        _require(diagnostic_ids == items_by_skill[skill_id]["diagnostic"], f"{skill_id} diagnostic coverage mismatch")
        _require(practice_ids == items_by_skill[skill_id]["practice"], f"{skill_id} practice coverage mismatch")
        _require(bool(diagnostic_ids) and bool(practice_ids), f"{skill_id} requires diagnostic and practice baseline coverage")
        _require((diagnostic_ids | practice_ids).issubset(item_ids), f"{skill_id} coverage references unknown item")

    diagnostic_count = sum(1 for item in items if item.get("item_type") == "diagnostic")
    practice_count = sum(1 for item in items if item.get("item_type") == "practice")
    _require(coverage.get("diagnostic_item_count") == diagnostic_count, "diagnostic coverage count mismatch")
    _require(coverage.get("practice_item_count") == practice_count, "practice coverage count mismatch")
    _require(coverage.get("total_item_count") == len(items), "total coverage count mismatch")
