from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from ai_learning_twin_learning_engine.curriculum_repository import (
    CurriculumRepositoryError,
    validate_learning_graph_payload,
)


ROOT = Path(__file__).resolve().parents[3]
G1 = ROOT / "data" / "curriculum" / "ir" / "math" / "g1"


def _load(name: str) -> dict:
    with (G1 / name).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def test_grade1_learning_graph_satisfies_contract() -> None:
    contract = _load("graph-contract.json")
    structure = _load("official-structure.json")
    graph = _load("learning-graph.json")

    validate_learning_graph_payload(contract=contract, structure=structure, graph=graph)

    assert graph["curriculum_id"] == "IR-MATH-G1"
    assert graph["milestone_state"] == "graph_draft"
    assert graph["source_artifact_sha256"] == structure["source_artifact_sha256"]
    assert graph["skills"]
    assert graph["misconceptions"]


def test_grade1_graph_covers_all_verified_sections_without_orphans() -> None:
    structure = _load("official-structure.json")
    graph = _load("learning-graph.json")
    coverage = _load("learning-graph-coverage.json")

    official_ids = {section["id"] for section in structure["sections"]}
    skill_ids = {skill["id"] for skill in graph["skills"]}
    covered_ids = {
        section_id
        for skill in graph["skills"]
        for section_id in skill["section_ids"]
    }

    assert len(official_ids) == 25
    assert covered_ids == official_ids
    assert coverage["official_section_count"] == 25
    assert coverage["covered_section_count"] == 25
    assert coverage["uncovered_section_ids"] == []
    assert coverage["orphan_skill_ids"] == []
    assert {item["section_id"] for item in coverage["sections"]} == official_ids
    assert {
        skill_id
        for item in coverage["sections"]
        for skill_id in item["skill_ids"]
    } == skill_ids


def test_grade1_graph_is_fahmio_authored_and_stays_below_human_review_gate() -> None:
    graph = _load("learning-graph.json")

    assert graph["authorship_policy"]["type"] == "fahmio-authored"
    assert graph["authorship_policy"]["official_section_titles_must_remain_null"] is True
    assert graph["authorship_policy"]["teacher_review_required_before_acceptance"] is True

    for misconception in graph["misconceptions"]:
        assert misconception["authorship"]["type"] == "fahmio-authored"

    for skill in graph["skills"]:
        assert skill["authorship"]["type"] == "fahmio-authored"
        assert skill["review_state"] in {"draft", "source-aligned"}
        assert skill["review_state"] not in {"teacher-reviewed", "accepted"}
        assert skill["title_fa"].strip()
        assert skill["objective_fa"].strip()
        assert skill["mastery_evidence"]


def test_grade1_graph_page_ranges_stay_inside_their_verified_sections() -> None:
    structure = _load("official-structure.json")
    graph = _load("learning-graph.json")
    by_id = {section["id"]: section for section in structure["sections"]}

    for skill in graph["skills"]:
        for page_range in skill["source_page_ranges"]:
            section = by_id[page_range["section_id"]]
            assert page_range["section_id"] in skill["section_ids"]
            assert section["printed_start_page"] <= page_range["printed_start_page"]
            assert page_range["printed_end_page"] <= section["printed_end_page"]
            assert 1 <= page_range["printed_start_page"] <= page_range["printed_end_page"] <= 175


def test_grade1_graph_rejects_broken_prerequisite() -> None:
    contract = _load("graph-contract.json")
    structure = _load("official-structure.json")
    graph = _load("learning-graph.json")
    broken = copy.deepcopy(graph)
    broken["skills"][-1]["prerequisite_skill_ids"] = ["IR-MATH-G1-NUM-999"]

    with pytest.raises(CurriculumRepositoryError, match="unknown prerequisite"):
        validate_learning_graph_payload(contract=contract, structure=structure, graph=broken)


def test_grade1_graph_rejects_prerequisite_cycle() -> None:
    contract = _load("graph-contract.json")
    structure = _load("official-structure.json")
    graph = _load("learning-graph.json")
    broken = copy.deepcopy(graph)
    first = broken["skills"][0]["id"]
    last = broken["skills"][-1]["id"]
    broken["skills"][0]["prerequisite_skill_ids"] = [last]
    broken["skills"][-1]["prerequisite_skill_ids"] = [first]

    with pytest.raises(CurriculumRepositoryError, match="cycle"):
        validate_learning_graph_payload(contract=contract, structure=structure, graph=broken)


def test_grade1_graph_rejects_page_range_outside_verified_section() -> None:
    contract = _load("graph-contract.json")
    structure = _load("official-structure.json")
    graph = _load("learning-graph.json")
    broken = copy.deepcopy(graph)
    broken["skills"][0]["source_page_ranges"][0]["printed_end_page"] = 8

    with pytest.raises(CurriculumRepositoryError, match="outside verified structure"):
        validate_learning_graph_payload(contract=contract, structure=structure, graph=broken)


def test_grade1_graph_rejects_orphan_misconception_reference() -> None:
    contract = _load("graph-contract.json")
    structure = _load("official-structure.json")
    graph = _load("learning-graph.json")
    broken = copy.deepcopy(graph)
    broken["skills"][0]["misconception_ids"] = ["IR-MATH-G1-MIS-999"]

    with pytest.raises(CurriculumRepositoryError, match="unknown misconception"):
        validate_learning_graph_payload(contract=contract, structure=structure, graph=broken)
