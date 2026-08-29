from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

BLOCKED_PENDING_HUMAN_REVIEW = "BLOCKED_PENDING_HUMAN_REVIEW"


def _repo_root() -> Path:
    current = Path(__file__).resolve()
    for parent in current.parents:
        if (parent / "data" / "curriculum").is_dir():
            return parent
    raise RuntimeError("Could not locate Fahmio repository root.")


def _read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


@dataclass(frozen=True)
class ReleaseReadinessEvidence:
    curriculum_id: str
    status: str
    required_artifacts_present: bool
    provenance_consistent: bool
    lifecycle_gate_safe: bool
    production_activation_allowed: bool
    digest_sha256: str
    checks: dict[str, Any]


def build_grade1_release_readiness_evidence(
    repo_root: Path | None = None,
) -> ReleaseReadinessEvidence:
    root = repo_root or _repo_root()

    manifest_path = (
        root
        / "data"
        / "curriculum"
        / "ir"
        / "math"
        / "g1"
        / "qa-evidence-manifest.json"
    )
    catalog_path = (
        root
        / "data"
        / "curriculum"
        / "ir"
        / "repository"
        / "catalog.json"
    )
    gate_path = (
        root
        / "data"
        / "curriculum"
        / "runtime"
        / "curriculum-lifecycle-gate.json"
    )

    manifest = _read_json(manifest_path)
    catalog = _read_json(catalog_path)
    gate = _read_json(gate_path)

    required_artifacts = list(manifest["required_artifacts"])
    missing_artifacts = [
        path for path in required_artifacts if not (root / path).is_file()
    ]
    required_artifacts_present = not missing_artifacts

    math_g1: dict[str, Any] | None = None
    for grade in catalog.get("grades", []):
        if grade.get("grade") != 1:
            continue
        for book in grade.get("books", []):
            if book.get("curriculum_id") == "IR-MATH-G1":
                math_g1 = book
                break

    if math_g1 is None:
        raise RuntimeError("IR-MATH-G1 is missing from curriculum catalog.")

    expected_source_sha256 = str(manifest["source_sha256"]).upper()
    catalog_source_sha256 = str(math_g1["source_sha256"]).upper()

    graph_contract = _read_json(
        root / "data" / "curriculum" / "ir" / "math" / "g1" / "graph-contract.json"
    )
    graph_source_sha256 = str(
        graph_contract["curriculum"]["source_artifact_sha256"]
    ).upper()

    item_contract = _read_json(
        root
        / "data"
        / "curriculum"
        / "ir"
        / "math"
        / "g1"
        / "item-bank-contract.json"
    )
    item_source_sha256 = str(item_contract["source_artifact_sha256"]).upper()

    provenance_consistent = (
        expected_source_sha256
        == catalog_source_sha256
        == graph_source_sha256
        == item_source_sha256
    )

    allowed_states = set(gate["allowed_states"])
    forbidden_states = set(gate["forbidden_states"])

    lifecycle_gate_safe = (
        gate.get("curriculum_id") == "IR-MATH-G1"
        and gate.get("default_activation") is False
        and gate.get("requires_audit_event") is True
        and {"teacher-reviewed", "accepted"}.issubset(allowed_states)
        and {"source-aligned", "draft", "diagnostic_practice_draft"}.issubset(
            forbidden_states
        )
    )

    production_activation_allowed = bool(
        manifest["activation_policy"]["production_activation_allowed"]
    )

    status = str(manifest["release_readiness"])
    if status.upper() != BLOCKED_PENDING_HUMAN_REVIEW:
        raise RuntimeError(
            "Grade 1 release readiness must remain BLOCKED_PENDING_HUMAN_REVIEW."
        )

    if production_activation_allowed:
        raise RuntimeError(
            "Grade 1 production activation must remain disabled for C1.7."
        )

    checks = {
        "required_artifacts": {
            "present": required_artifacts_present,
            "missing": missing_artifacts,
        },
        "provenance": {
            "consistent": provenance_consistent,
            "source_sha256": expected_source_sha256,
        },
        "runtime_gate": {
            "safe": lifecycle_gate_safe,
            "default_activation": gate.get("default_activation"),
            "requires_audit_event": gate.get("requires_audit_event"),
        },
        "human_review": {
            "required": bool(
                manifest["activation_policy"]["requires_genuine_human_review"]
            ),
            "separate_release_decision_required": bool(
                manifest["activation_policy"]["requires_separate_release_decision"]
            ),
        },
    }

    canonical = json.dumps(
        {
            "curriculum_id": manifest["curriculum_id"],
            "status": status,
            "checks": checks,
        },
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    digest = hashlib.sha256(canonical).hexdigest()

    return ReleaseReadinessEvidence(
        curriculum_id=str(manifest["curriculum_id"]),
        status=BLOCKED_PENDING_HUMAN_REVIEW,
        required_artifacts_present=required_artifacts_present,
        provenance_consistent=provenance_consistent,
        lifecycle_gate_safe=lifecycle_gate_safe,
        production_activation_allowed=production_activation_allowed,
        digest_sha256=digest,
        checks=checks,
    )