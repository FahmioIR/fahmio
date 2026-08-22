from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from ai_learning_twin_learning_engine.grade1_review import (
    Grade1ReviewError,
    build_acceptance_plan,
    build_review_package,
    inventory_digest,
    validate_human_submission,
    validate_review_manifest,
)


ROOT = Path(__file__).resolve().parents[3]
G1 = ROOT / "data" / "curriculum" / "ir" / "math" / "g1"


def load(name: str) -> dict:
    return json.loads((G1 / name).read_text(encoding="utf-8"))


def synthetic_submission(graph: dict, bank: dict, digest: str, schema: dict) -> dict:
    checklist = {field: True for field in schema["checklist_fields"]}
    decisions = []
    for record_type, records in (("skill", graph["skills"]), ("item", bank["items"])):
        for record in records:
            decisions.append({
                "record_type": record_type,
                "record_id": record["id"],
                "record_version": record["version"],
                "decision": "accept",
                "rationale": "human rationale placeholder",
                "checklist": checklist,
            })
    return {
        "submission_id": "REAL-REVIEW-PLACEHOLDER",
        "inventory_digest": digest,
        "reviewer": {
            "reference": "PRIVATE-REVIEWER-REFERENCE",
            "qualification_evidence_reference": "PRIVATE-QUALIFICATION-REFERENCE",
            "qualification_scope": "grade1-primary-mathematics",
        },
        "decisions": decisions,
        "human_attestation": schema["human_attestation_required_value"],
        "submitted_at": "2026-08-22T00:00:00Z",
    }


def test_manifest_locks_exact_grade1_inventory() -> None:
    graph, bank, manifest = load("learning-graph.json"), load("item-bank.json"), load("review-manifest.json")
    digest = validate_review_manifest(manifest, graph, bank)
    assert digest == inventory_digest(graph, bank)
    assert len(digest) == 64


def test_review_package_persists_inventory_and_package_hashes() -> None:
    graph, bank, manifest = load("learning-graph.json"), load("item-bank.json"), load("review-manifest.json")
    package = build_review_package(manifest, graph, bank)
    assert package["inventory_digest"] == inventory_digest(graph, bank)
    assert len(package["package_sha256"]) == 64
    assert len(package["inventory"]["skills"]) == 25
    assert len(package["inventory"]["items"]) == 50
    assert package["acceptance_evidence"] is False
    assert package["requires_genuine_qualified_human_review"] is True


def test_manifest_rejects_stale_inventory() -> None:
    graph, bank, manifest = load("learning-graph.json"), load("item-bank.json"), load("review-manifest.json")
    stale = copy.deepcopy(bank)
    stale["items"][0]["version"] = "9.9.9"
    assert inventory_digest(graph, stale) != inventory_digest(graph, bank)


def test_valid_human_submission_can_create_non_mutating_acceptance_plan() -> None:
    graph, bank = load("learning-graph.json"), load("item-bank.json")
    manifest, schema = load("review-manifest.json"), load("review-schema.json")
    digest = validate_review_manifest(manifest, graph, bank)
    submission = synthetic_submission(graph, bank, digest, schema)
    validate_human_submission(submission, schema=schema, expected_inventory_digest=digest, graph=graph, bank=bank)
    plan = build_acceptance_plan(submission)
    assert len(plan["accepted_records"]) == 75
    assert plan["mutates_curriculum"] is False
    assert plan["requires_visible_acceptance_lifecycle"] is True


def test_synthetic_marker_is_never_acceptance_evidence() -> None:
    graph, bank = load("learning-graph.json"), load("item-bank.json")
    manifest, schema = load("review-manifest.json"), load("review-schema.json")
    digest = validate_review_manifest(manifest, graph, bank)
    submission = synthetic_submission(graph, bank, digest, schema)
    submission["submission_id"] = "SYNTHETIC / NON-HUMAN / NOT ACCEPTANCE EVIDENCE"
    with pytest.raises(Grade1ReviewError, match="synthetic"):
        validate_human_submission(submission, schema=schema, expected_inventory_digest=digest, graph=graph, bank=bank)


def test_missing_qualification_or_attestation_fails_closed() -> None:
    graph, bank = load("learning-graph.json"), load("item-bank.json")
    manifest, schema = load("review-manifest.json"), load("review-schema.json")
    digest = validate_review_manifest(manifest, graph, bank)
    submission = synthetic_submission(graph, bank, digest, schema)
    del submission["reviewer"]["qualification_evidence_reference"]
    with pytest.raises(Grade1ReviewError, match="qualification"):
        validate_human_submission(submission, schema=schema, expected_inventory_digest=digest, graph=graph, bank=bank)
    submission = synthetic_submission(graph, bank, digest, schema)
    submission["human_attestation"] = ""
    with pytest.raises(Grade1ReviewError, match="attestation"):
        validate_human_submission(submission, schema=schema, expected_inventory_digest=digest, graph=graph, bank=bank)


def test_partial_review_and_stale_record_version_fail_closed() -> None:
    graph, bank = load("learning-graph.json"), load("item-bank.json")
    manifest, schema = load("review-manifest.json"), load("review-schema.json")
    digest = validate_review_manifest(manifest, graph, bank)
    partial = synthetic_submission(graph, bank, digest, schema)
    partial["decisions"].pop()
    with pytest.raises(Grade1ReviewError, match="complete locked inventory"):
        validate_human_submission(partial, schema=schema, expected_inventory_digest=digest, graph=graph, bank=bank)
    stale = synthetic_submission(graph, bank, digest, schema)
    stale["decisions"][0]["record_version"] = "9.9.9"
    with pytest.raises(Grade1ReviewError, match="stale"):
        validate_human_submission(stale, schema=schema, expected_inventory_digest=digest, graph=graph, bank=bank)
