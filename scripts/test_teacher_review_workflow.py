from __future__ import annotations

import copy
import importlib.util
import json
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPLY_PATH = ROOT / "scripts" / "apply_teacher_review.py"
DATA_REL = Path("data/curriculum/ir/math/g8")

spec = importlib.util.spec_from_file_location("apply_teacher_review", APPLY_PATH)
module = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(module)

def load(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)

def write(path: Path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")

def review_record():
    checklist = {
        "source_alignment": True,
        "atomic_granularity": True,
        "prerequisite_logic": True,
        "mastery_evidence": True,
        "misconception_mapping": True,
        "diagnostic_clarity": True,
        "age_appropriate_language": True,
    }
    return {
        "schema_version": "1.0.0",
        "review_id": "IR-MATH-G8-REVIEW-TEST-001",
        "review_origin": "human_teacher_review",
        "human_attestation": True,
        "reviewer": {
            "reviewer_id": "teacher-test",
            "reviewer_name": "Test Teacher",
            "reviewer_role": "grade_8_mathematics_teacher",
            "qualification_evidence": {
                "kind": "institutional_attestation",
                "reference": "test-fixture-only",
            },
        },
        "reviewed_at": "2026-08-14T18:00:00+03:30",
        "source_artifact_sha256": module.SOURCE_SHA,
        "skill_decisions": [{
            "id": "IR-MATH-G8-NUM-001",
            "decision": "accept",
            "rationale": "Test fixture validates the first prerequisite-free skill.",
            "checklist": checklist,
        }],
        "diagnostic_decisions": [{
            "id": "IR-MATH-G8-DIAG-CH01-001",
            "decision": "accept",
            "rationale": "Test fixture validates linked diagnostic evidence.",
            "checklist": checklist,
        }],
    }

with tempfile.TemporaryDirectory() as temp:
    repo = Path(temp)
    source_data = ROOT / DATA_REL
    target_data = repo / DATA_REL
    shutil.copytree(source_data, target_data)

    record = review_record()
    outputs, counts = module.prepare_changes(repo, record)
    assert counts["accepted_skills"] == 1
    assert counts["accepted_diagnostics"] == 1
    assert len(outputs) == 6

    for path, payload in outputs.items():
        module.write_json(path, payload)

    assert load(target_data / "skills.json")["accepted_skill_count"] == 1
    assert load(target_data / "teacher-review-manifest.json")["accepted_skill_count"] == 1
    assert (target_data / "teacher-review-records" / "IR-MATH-G8-REVIEW-TEST-001.json").exists()

    revoke = copy.deepcopy(record)
    revoke["review_id"] = "IR-MATH-G8-REVIEW-TEST-004"
    revoke["reviewed_at"] = "2026-08-14T18:05:00+03:30"
    revoke["skill_decisions"][0]["decision"] = "revise"
    revoke["skill_decisions"][0]["rationale"] = "Test fixture revokes prior acceptance for revision."
    revoke["diagnostic_decisions"][0]["decision"] = "reject"
    revoke["diagnostic_decisions"][0]["rationale"] = "Test fixture revokes prior diagnostic acceptance."
    outputs, counts = module.prepare_changes(repo, revoke)
    assert counts["accepted_skills"] == 0
    assert counts["accepted_diagnostics"] == 0

    for path, payload in outputs.items():
        module.write_json(path, payload)

    assert load(target_data / "skills.json")["accepted_skill_count"] == 0
    assert load(target_data / "teacher-review-manifest.json")["accepted_diagnostic_count"] == 0

    invalid_role = copy.deepcopy(record)
    invalid_role["review_id"] = "IR-MATH-G8-REVIEW-TEST-002"
    invalid_role["reviewer"]["reviewer_role"] = "ai_tutor"
    try:
        module.validate_record(invalid_role)
    except ValueError:
        pass
    else:
        raise AssertionError("unqualified reviewer role was accepted")

    invalid_attestation = copy.deepcopy(record)
    invalid_attestation["review_id"] = "IR-MATH-G8-REVIEW-TEST-003"
    invalid_attestation["human_attestation"] = False
    try:
        module.validate_record(invalid_attestation)
    except ValueError:
        pass
    else:
        raise AssertionError("missing human attestation was accepted")

print("Teacher review workflow tests: PASS")
print("Qualified role enforcement: PASS")
print("Human attestation enforcement: PASS")
print("Prerequisite-free acceptance fixture: PASS")
print("Review revocation semantics: PASS")
