from __future__ import annotations

import argparse
import copy
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

SOURCE_SHA = "9614B7B431F5591333F2AF87E7D2878C7BB839588BFFBF8FFE0E65D39B04A758"
REQUIRED_ROLE = "grade_8_mathematics_teacher"
CHECKLIST_KEYS = (
    "source_alignment",
    "atomic_granularity",
    "prerequisite_logic",
    "mastery_evidence",
    "misconception_mapping",
    "diagnostic_clarity",
    "age_appropriate_language",
)
REVIEW_ID_RE = re.compile(r"^IR-MATH-G8-REVIEW-[A-Z0-9][A-Z0-9-]{2,63}$")

def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)

def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    with temp.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    temp.replace(path)

def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)

def parse_reviewed_at(value: Any) -> None:
    require(isinstance(value, str) and value.strip(), "reviewed_at is required")
    normalized = value.replace("Z", "+00:00")
    parsed = datetime.fromisoformat(normalized)
    require(parsed.tzinfo is not None, "reviewed_at must include a timezone offset")

def validate_decision(decision: dict[str, Any], *, kind: str) -> None:
    expected = {"id", "decision", "rationale", "checklist"}
    require(set(decision) == expected, f"{kind} decision keys must be exactly {sorted(expected)}")
    require(isinstance(decision["id"], str) and decision["id"].strip(), f"{kind} decision id is required")
    require(decision["decision"] in {"accept", "revise", "reject"}, f"invalid {kind} decision")
    require(isinstance(decision["rationale"], str) and len(decision["rationale"].strip()) >= 8, f"{kind} rationale is too short")
    checklist = decision["checklist"]
    require(isinstance(checklist, dict), f"{kind} checklist must be an object")
    require(set(checklist) == set(CHECKLIST_KEYS), f"{kind} checklist keys are incomplete")
    require(all(isinstance(checklist[key], bool) for key in CHECKLIST_KEYS), f"{kind} checklist values must be booleans")
    if decision["decision"] == "accept":
        require(all(checklist[key] for key in CHECKLIST_KEYS), f"accepted {kind} {decision['id']} must pass every checklist item")

def validate_record(record: dict[str, Any]) -> None:
    required = {
        "schema_version", "review_id", "review_origin", "human_attestation",
        "reviewer", "reviewed_at", "source_artifact_sha256",
        "skill_decisions", "diagnostic_decisions",
    }
    require(set(record) == required, f"review record keys must be exactly {sorted(required)}")
    require(record["schema_version"] == "1.0.0", "unsupported review schema")
    require(isinstance(record["review_id"], str) and REVIEW_ID_RE.fullmatch(record["review_id"]) is not None, "invalid review_id")
    require(record["review_origin"] == "human_teacher_review", "review_origin must be human_teacher_review")
    require(record["human_attestation"] is True, "human_attestation must be true")
    require(record["source_artifact_sha256"] == SOURCE_SHA, "source artifact SHA mismatch")
    parse_reviewed_at(record["reviewed_at"])

    reviewer = record["reviewer"]
    require(isinstance(reviewer, dict), "reviewer must be an object")
    require(set(reviewer) == {"reviewer_id", "reviewer_name", "reviewer_role", "qualification_evidence"}, "reviewer keys are invalid")
    require(isinstance(reviewer["reviewer_id"], str) and len(reviewer["reviewer_id"].strip()) >= 3, "reviewer_id is required")
    require(isinstance(reviewer["reviewer_name"], str) and len(reviewer["reviewer_name"].strip()) >= 2, "reviewer_name is required")
    require(reviewer["reviewer_role"] == REQUIRED_ROLE, "reviewer_role must be grade_8_mathematics_teacher")

    evidence = reviewer["qualification_evidence"]
    require(isinstance(evidence, dict), "qualification_evidence must be an object")
    require(set(evidence) == {"kind", "reference"}, "qualification_evidence keys are invalid")
    require(evidence["kind"] in {"school_employment", "teaching_credential", "institutional_attestation", "other_verifiable"}, "qualification evidence kind is invalid")
    require(isinstance(evidence["reference"], str) and len(evidence["reference"].strip()) >= 3, "qualification evidence reference is required")

    require(isinstance(record["skill_decisions"], list), "skill_decisions must be an array")
    require(isinstance(record["diagnostic_decisions"], list), "diagnostic_decisions must be an array")
    require(record["skill_decisions"] or record["diagnostic_decisions"], "review record contains no decisions")

    for decision in record["skill_decisions"]:
        validate_decision(decision, kind="skill")
    for decision in record["diagnostic_decisions"]:
        validate_decision(decision, kind="diagnostic")

    skill_ids = [item["id"] for item in record["skill_decisions"]]
    diag_ids = [item["id"] for item in record["diagnostic_decisions"]]
    require(len(skill_ids) == len(set(skill_ids)), "duplicate skill decision id")
    require(len(diag_ids) == len(set(diag_ids)), "duplicate diagnostic decision id")

def diagnostic_files(data_dir: Path) -> list[Path]:
    return [
        data_dir / "diagnostics-ch01.json",
        data_dir / "diagnostics-ch02-ch03.json",
        data_dir / "diagnostics-ch04-ch06.json",
    ]

def prepare_changes(repo_root: Path, record: dict[str, Any]) -> tuple[dict[Path, dict[str, Any]], dict[str, int]]:
    validate_record(record)
    data_dir = repo_root / "data" / "curriculum" / "ir" / "math" / "g8"
    skills_path = data_dir / "skills.json"
    manifest_path = data_dir / "teacher-review-manifest.json"

    skills_doc = load_json(skills_path)
    manifest = load_json(manifest_path)
    diag_docs = {path: load_json(path) for path in diagnostic_files(data_dir)}

    require(manifest["source_artifact_sha256"] == SOURCE_SHA, "manifest source SHA mismatch")
    require(manifest["required_reviewer_role"] == REQUIRED_ROLE, "manifest reviewer role mismatch")
    require(record["review_id"] not in {entry["review_id"] for entry in manifest["records"]}, "review_id already applied")

    skills = {skill["id"]: skill for skill in skills_doc["skills"]}
    diagnostics: dict[str, tuple[dict[str, Any], Path]] = {}
    for path, document in diag_docs.items():
        for diagnostic in document["diagnostics"]:
            diagnostics[diagnostic["id"]] = (diagnostic, path)

    for decision in record["skill_decisions"]:
        require(decision["id"] in skills, f"unknown skill {decision['id']}")
    for decision in record["diagnostic_decisions"]:
        require(decision["id"] in diagnostics, f"unknown diagnostic {decision['id']}")

    candidate_skills = copy.deepcopy(skills_doc)
    candidate_diag_docs = copy.deepcopy(diag_docs)
    candidate_manifest = copy.deepcopy(manifest)

    candidate_skill_map = {skill["id"]: skill for skill in candidate_skills["skills"]}
    candidate_diag_map: dict[str, dict[str, Any]] = {}
    for path, document in candidate_diag_docs.items():
        for diagnostic in document["diagnostics"]:
            candidate_diag_map[diagnostic["id"]] = diagnostic

    for decision in record["skill_decisions"]:
        candidate_skill_map[decision["id"]]["review_status"] = (
            "accepted" if decision["decision"] == "accept" else "source-aligned"
        )

    for decision in record["diagnostic_decisions"]:
        candidate_diag_map[decision["id"]]["review_status"] = (
            "accepted" if decision["decision"] == "accept" else "draft"
        )

    accepted_skill_ids = {
        skill_id
        for skill_id, skill in candidate_skill_map.items()
        if skill["review_status"] == "accepted"
    }
    accepted_diag_ids = {
        diagnostic_id
        for diagnostic_id, diagnostic in candidate_diag_map.items()
        if diagnostic["review_status"] == "accepted"
    }

    for skill_id in accepted_skill_ids:
        for prerequisite_id in candidate_skill_map[skill_id]["prerequisite_ids"]:
            require(
                prerequisite_id in accepted_skill_ids,
                f"accepted skill {skill_id} requires accepted prerequisite {prerequisite_id}",
            )

    for diagnostic_id in accepted_diag_ids:
        for skill_id in candidate_diag_map[diagnostic_id]["skill_ids"]:
            require(
                skill_id in accepted_skill_ids,
                f"accepted diagnostic {diagnostic_id} requires accepted linked skill {skill_id}",
            )

    candidate_skills["accepted_skill_count"] = len(accepted_skill_ids)
    candidate_manifest["accepted_skill_count"] = len(accepted_skill_ids)
    candidate_manifest["accepted_diagnostic_count"] = len(accepted_diag_ids)
    candidate_manifest["workflow_status"] = (
        "parent_m1_acceptance_threshold_reached"
        if 80 <= len(accepted_skill_ids) <= 150
        else "qualified_teacher_review_in_progress"
    )
    candidate_manifest["records"].append(
        {
            "review_id": record["review_id"],
            "reviewed_at": record["reviewed_at"],
            "reviewer_id": record["reviewer"]["reviewer_id"],
            "reviewer_role": record["reviewer"]["reviewer_role"],
            "record_path": f"teacher-review-records/{record['review_id']}.json",
            "skill_decision_count": len(record["skill_decisions"]),
            "diagnostic_decision_count": len(record["diagnostic_decisions"]),
        }
    )

    outputs: dict[Path, dict[str, Any]] = {
        skills_path: candidate_skills,
        manifest_path: candidate_manifest,
        data_dir / "teacher-review-records" / f"{record['review_id']}.json": record,
    }
    outputs.update(candidate_diag_docs)

    return outputs, {
        "accepted_skills": len(accepted_skill_ids),
        "accepted_diagnostics": len(accepted_diag_ids),
    }

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Apply a qualified human Grade 8 mathematics teacher review record."
    )
    parser.add_argument("--record", required=True, type=Path)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Validate and preview only (default).")
    mode.add_argument("--apply", action="store_true", help="Write reviewed state and immutable review record.")
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    record = load_json(args.record.resolve())
    outputs, counts = prepare_changes(repo_root, record)

    print(f"review_id={record['review_id']}")
    print(f"reviewer_role={record['reviewer']['reviewer_role']}")
    print(f"human_attestation={record['human_attestation']}")
    print(f"skill_decisions={len(record['skill_decisions'])}")
    print(f"diagnostic_decisions={len(record['diagnostic_decisions'])}")
    print(f"resulting_accepted_skills={counts['accepted_skills']}")
    print(f"resulting_accepted_diagnostics={counts['accepted_diagnostics']}")

    if not args.apply:
        print("mode=DRY_RUN")
        print("mutations=NONE")
        return 0

    for path, payload in outputs.items():
        write_json(path, payload)

    print("mode=APPLY")
    print(f"files_written={len(outputs)}")
    print("Human review record applied. Commit the resulting changes through the normal GitHub lifecycle.")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"teacher review apply: FAIL - {exc}", file=sys.stderr)
        raise
