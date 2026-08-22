from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from ai_learning_twin_learning_engine.grade1_qa import (
    Grade1QAError,
    build_evidence_summary,
    validate_accessibility,
    validate_provenance,
    validate_release_readiness,
    validate_versions,
)

ROOT = Path(__file__).resolve().parents[3]
G1 = ROOT / "data" / "curriculum" / "ir" / "math" / "g1"


def load(name: str) -> dict:
    return json.loads((G1 / name).read_text(encoding="utf-8"))


def test_release_readiness_stays_blocked_pending_human_review() -> None:
    manifest = load("qa-evidence-manifest.json")
    validate_release_readiness(manifest)
    invalid = copy.deepcopy(manifest)
    invalid["release_readiness"] = "ready"
    with pytest.raises(Grade1QAError, match="blocked"):
        validate_release_readiness(invalid)


def test_provenance_and_versions_match_locked_artifacts() -> None:
    manifest = load("qa-evidence-manifest.json")
    review_manifest = load("review-manifest.json")
    graph = load("learning-graph.json")
    bank = load("item-bank.json")
    validate_provenance(manifest, review_manifest)
    validate_versions(manifest, graph, bank)


def test_accessibility_baseline_for_persian_item_bank() -> None:
    validate_accessibility(load("item-bank.json"))


def test_evidence_summary_is_deterministic_and_non_active() -> None:
    manifest = load("qa-evidence-manifest.json")
    graph = load("learning-graph.json")
    bank = load("item-bank.json")
    first = build_evidence_summary(manifest, graph, bank)
    second = build_evidence_summary(manifest, graph, bank)
    assert first == second
    assert first["skill_count"] == 25
    assert first["item_count"] == 50
    assert first["production_activation_allowed"] is False
    assert len(first["evidence_digest"]) == 64
