from __future__ import annotations

import hashlib
import json
from typing import Any


class Grade1QAError(ValueError):
    pass


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Grade1QAError(message)


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest().upper()


def validate_release_readiness(manifest: dict[str, Any]) -> None:
    _require(manifest.get("curriculum_id") == "IR-MATH-G1", "curriculum mismatch")
    _require(manifest.get("release_readiness") == "blocked_pending_human_review", "release must remain blocked pending human review")
    policy = manifest.get("activation_policy") or {}
    _require(policy.get("production_activation_allowed") is False, "production activation must remain disabled")
    _require(policy.get("requires_genuine_human_review") is True, "genuine human review requirement missing")


def validate_provenance(manifest: dict[str, Any], review_manifest: dict[str, Any]) -> None:
    _require(manifest.get("source_sha256") == review_manifest.get("source_artifact_sha256"), "source provenance hash mismatch")


def validate_versions(manifest: dict[str, Any], graph: dict[str, Any], bank: dict[str, Any]) -> None:
    expected = manifest.get("expected_versions") or {}
    _require(graph.get("graph_version") == expected.get("learning_graph"), "learning graph version mismatch")
    _require(bank.get("bank_version") == expected.get("item_bank"), "item bank version mismatch")


def validate_accessibility(bank: dict[str, Any]) -> None:
    items = bank.get("items") or []
    _require(bool(items), "item bank is empty")
    supported_response_types = {"integer", "single_choice", "ordered_sequence"}
    for item in items:
        prompt = item.get("prompt_fa")
        _require(isinstance(prompt, str) and bool(prompt.strip()), "prompt_fa is required")
        response = item.get("response") or {}
        response_type = response.get("type")
        _require(response_type in supported_response_types, "unsupported response type")
        if response_type == "single_choice":
            options = response.get("options") or []
            _require(len(options) >= 2, "single choice needs at least two labeled options")
            for option in options:
                _require(bool((option.get("text_fa") or "").strip()), "choice labels must not be empty")
        if response_type == "ordered_sequence":
            evaluation = item.get("evaluation") or {}
            sequence = evaluation.get("correct_sequence")
            _require(isinstance(sequence, list) and bool(sequence), "ordered sequence needs a non-empty correct_sequence")


def build_evidence_summary(manifest: dict[str, Any], graph: dict[str, Any], bank: dict[str, Any]) -> dict[str, Any]:
    payload = {
        "curriculum_id": manifest["curriculum_id"],
        "release_readiness": manifest["release_readiness"],
        "learning_graph_version": graph.get("graph_version"),
        "item_bank_version": bank.get("bank_version"),
        "skill_count": len(graph.get("skills") or []),
        "item_count": len(bank.get("items") or []),
        "production_activation_allowed": False,
    }
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    payload["evidence_digest"] = sha256_text(canonical)
    return payload
