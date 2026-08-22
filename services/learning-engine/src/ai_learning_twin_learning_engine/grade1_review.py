from __future__ import annotations

import hashlib
import json
from typing import Any


class Grade1ReviewError(ValueError):
    pass


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Grade1ReviewError(message)


def canonical_inventory(graph: dict[str, Any], bank: dict[str, Any]) -> dict[str, Any]:
    return {
        "skills": sorted(
            ({"id": skill.get("id"), "version": skill.get("version")} for skill in graph.get("skills") or []),
            key=lambda value: value["id"] or "",
        ),
        "items": sorted(
            ({"id": item.get("id"), "version": item.get("version")} for item in bank.get("items") or []),
            key=lambda value: value["id"] or "",
        ),
    }


def inventory_digest(graph: dict[str, Any], bank: dict[str, Any]) -> str:
    payload = json.dumps(canonical_inventory(graph, bank), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest().upper()


def validate_review_manifest(manifest: dict[str, Any], graph: dict[str, Any], bank: dict[str, Any]) -> str:
    _require(manifest.get("curriculum_id") == "IR-MATH-G1", "review manifest curriculum mismatch")
    _require(graph.get("graph_version") == manifest["learning_graph"]["expected_version"], "stale graph version")
    _require(bank.get("bank_version") == manifest["item_bank"]["expected_version"], "stale item bank version")
    skills = graph.get("skills") or []
    items = bank.get("items") or []
    _require(len(skills) == manifest["learning_graph"]["expected_skill_count"], "skill inventory count mismatch")
    _require(len(items) == manifest["item_bank"]["expected_item_count"], "item inventory count mismatch")
    _require(sum(item.get("item_type") == "diagnostic" for item in items) == manifest["item_bank"]["expected_diagnostic_count"], "diagnostic inventory count mismatch")
    _require(sum(item.get("item_type") == "practice" for item in items) == manifest["item_bank"]["expected_practice_count"], "practice inventory count mismatch")
    return inventory_digest(graph, bank)


def build_review_package(
    manifest: dict[str, Any], graph: dict[str, Any], bank: dict[str, Any]
) -> dict[str, Any]:
    digest = validate_review_manifest(manifest, graph, bank)
    inventory = canonical_inventory(graph, bank)
    package = {
        "schema_version": "1.0.0",
        "curriculum_id": "IR-MATH-G1",
        "review_cycle": manifest.get("review_cycle"),
        "inventory_digest": digest,
        "source_artifact_sha256": manifest.get("source_artifact_sha256"),
        "graph_version": graph.get("graph_version"),
        "bank_version": bank.get("bank_version"),
        "inventory": inventory,
        "skill_review_context": [
            {
                "id": skill.get("id"),
                "version": skill.get("version"),
                "title_fa": skill.get("title_fa"),
                "objective_fa": skill.get("objective_fa"),
                "section_ids": skill.get("section_ids"),
                "mastery_evidence": skill.get("mastery_evidence"),
                "misconception_ids": skill.get("misconception_ids"),
            }
            for skill in graph.get("skills") or []
        ],
        "item_review_context": [
            {
                "id": item.get("id"),
                "version": item.get("version"),
                "item_type": item.get("item_type"),
                "skill_id": item.get("skill_id"),
                "prompt_fa": item.get("prompt_fa"),
                "purpose_fa": item.get("purpose_fa"),
                "objective_fa": item.get("objective_fa"),
                "misconception_ids": item.get("misconception_ids"),
                "response": item.get("response"),
                "evaluation": item.get("evaluation"),
                "expected_evidence": item.get("expected_evidence"),
            }
            for item in bank.get("items") or []
        ],
        "acceptance_evidence": False,
        "requires_genuine_qualified_human_review": True,
    }
    package_bytes = json.dumps(package, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    package["package_sha256"] = hashlib.sha256(package_bytes).hexdigest().upper()
    return package


def validate_human_submission(
    submission: dict[str, Any],
    *,
    schema: dict[str, Any],
    expected_inventory_digest: str,
    graph: dict[str, Any],
    bank: dict[str, Any],
) -> None:
    required = set(schema.get("required_top_level_fields") or [])
    _require(required.issubset(submission), "human review submission missing required fields")
    _require(submission.get("inventory_digest") == expected_inventory_digest, "stale or mismatched review inventory digest")

    serialized = json.dumps(submission, ensure_ascii=False).upper()
    for marker in schema.get("forbidden_markers") or []:
        _require(marker.upper() not in serialized, "synthetic or automation marker is forbidden in acceptance evidence")

    reviewer = submission.get("reviewer") or {}
    _require(set(schema.get("reviewer_required_fields") or []).issubset(reviewer), "reviewer qualification evidence is incomplete")
    _require(reviewer.get("qualification_scope") == schema.get("qualification_scope_required_value"), "reviewer qualification scope mismatch")

    expected_attestation = schema.get("human_attestation_required_value")
    _require(submission.get("human_attestation") == expected_attestation, "explicit human attestation is required")

    skill_versions = {value.get("id"): value.get("version") for value in graph.get("skills") or []}
    item_versions = {value.get("id"): value.get("version") for value in bank.get("items") or []}
    decisions = submission.get("decisions")
    _require(isinstance(decisions, list), "decisions must be a list")
    _require(len(decisions) == len(skill_versions) + len(item_versions), "review must cover the complete locked inventory")

    seen: set[tuple[str, str]] = set()
    allowed_decisions = set(schema.get("decisions") or [])
    checklist_fields = set(schema.get("checklist_fields") or [])
    required_decision_fields = set(schema.get("decision_required_fields") or [])
    for decision in decisions:
        _require(required_decision_fields.issubset(decision), "review decision missing required fields")
        record_type = decision.get("record_type")
        record_id = decision.get("record_id")
        key = (record_type, record_id)
        _require(key not in seen, "duplicate review decision")
        seen.add(key)
        versions = skill_versions if record_type == "skill" else item_versions if record_type == "item" else None
        _require(versions is not None and record_id in versions, "review decision references unknown record")
        _require(decision.get("record_version") == versions[record_id], "review decision record version is stale")
        value = decision.get("decision")
        _require(value in allowed_decisions, "invalid review decision")
        checklist = decision.get("checklist") or {}
        _require(checklist_fields == set(checklist), "review checklist is incomplete")
        _require(all(isinstance(checklist[field], bool) for field in checklist_fields), "review checklist values must be boolean")
        rationale = decision.get("rationale")
        if value in {"revise", "reject"}:
            _require(isinstance(rationale, str) and bool(rationale.strip()), "revise/reject requires rationale")
        if value == "revise":
            revision = decision.get("suggested_revision")
            _require(isinstance(revision, str) and bool(revision.strip()), "revise requires suggested revision")


def build_acceptance_plan(submission: dict[str, Any]) -> dict[str, Any]:
    """Return a non-mutating plan. Applying acceptance remains a separate visible lifecycle."""
    accepted = [
        {"record_type": value["record_type"], "record_id": value["record_id"], "record_version": value["record_version"]}
        for value in submission.get("decisions") or []
        if value.get("decision") == "accept"
    ]
    return {
        "submission_id": submission.get("submission_id"),
        "inventory_digest": submission.get("inventory_digest"),
        "accepted_records": accepted,
        "mutates_curriculum": False,
        "requires_visible_acceptance_lifecycle": True,
    }
