from __future__ import annotations

import json
import re
import sys
from collections import defaultdict, deque
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "curriculum" / "ir" / "math" / "g8"
SHA = "9614B7B431F5591333F2AF87E7D2878C7BB839588BFFBF8FFE0E65D39B04A758"
REQUIRED_ROLE = "grade_8_mathematics_teacher"
EXPECTED = {
    "IR-MATH-G8-CH-01": 20,
    "IR-MATH-G8-CH-02": 12,
    "IR-MATH-G8-CH-03": 22,
    "IR-MATH-G8-CH-04": 16,
    "IR-MATH-G8-CH-05": 12,
    "IR-MATH-G8-CH-06": 16,
}
SKILL_RE = re.compile(r"^IR-MATH-G8-[A-Z]{2,8}-[0-9]{3}$")
MIS_RE = re.compile(r"^IR-MATH-G8-MIS-[0-9]{3}$")
DIAG_RE = re.compile(r"^IR-MATH-G8-DIAG-CH[0-9]{2}-[0-9]{3}$")
REVIEW_ID_RE = re.compile(r"^IR-MATH-G8-REVIEW-[A-Z0-9][A-Z0-9-]{2,63}$")
CHECKLIST = {
    "source_alignment",
    "atomic_granularity",
    "prerequisite_logic",
    "mastery_evidence",
    "misconception_mapping",
    "diagnostic_clarity",
    "age_appropriate_language",
}

def load(name: str) -> dict:
    with (DATA / name).open("r", encoding="utf-8") as handle:
        return json.load(handle)

def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)

def validate_dag(skills: list[dict]) -> None:
    ids = {skill["id"] for skill in skills}
    indegree = {skill_id: 0 for skill_id in ids}
    edges: dict[str, list[str]] = defaultdict(list)
    for skill in skills:
        skill_id = skill["id"]
        prerequisites = skill["prerequisite_ids"]
        require(len(prerequisites) == len(set(prerequisites)), f"duplicate prerequisite in {skill_id}")
        for prerequisite in prerequisites:
            require(prerequisite in ids, f"missing prerequisite {prerequisite} for {skill_id}")
            require(prerequisite != skill_id, f"self prerequisite in {skill_id}")
            edges[prerequisite].append(skill_id)
            indegree[skill_id] += 1
    queue = deque(sorted(key for key, value in indegree.items() if value == 0))
    seen = 0
    while queue:
        current = queue.popleft()
        seen += 1
        for target in edges[current]:
            indegree[target] -= 1
            if indegree[target] == 0:
                queue.append(target)
    require(seen == len(ids), "prerequisite graph contains a cycle")

def validate_diagnostic_items(items, skill_ids, mis_ids, lesson_ids):
    seen = set()
    coverage = defaultdict(int)
    for diagnostic in items:
        diagnostic_id = diagnostic["id"]
        require(DIAG_RE.fullmatch(diagnostic_id), f"invalid diagnostic id {diagnostic_id}")
        require(diagnostic_id not in seen, f"duplicate diagnostic {diagnostic_id}")
        seen.add(diagnostic_id)
        require(diagnostic["authorship"] == "independently_authored", f"authorship mismatch {diagnostic_id}")
        require(diagnostic["review_status"] in {"draft", "accepted"}, f"invalid diagnostic review status {diagnostic_id}")
        require(len(diagnostic["options_fa"]) == 4 and len(set(diagnostic["options_fa"])) == 4, f"options invalid {diagnostic_id}")
        require(0 <= diagnostic["correct_option_index"] < 4, f"correct index invalid {diagnostic_id}")
        for skill_id in diagnostic["skill_ids"]:
            require(skill_id in skill_ids, f"{diagnostic_id} missing skill {skill_id}")
            coverage[skill_id] += 1
        for misconception_id in diagnostic["misconception_ids"]:
            require(misconception_id in mis_ids, f"{diagnostic_id} missing misconception {misconception_id}")
        alignment = diagnostic["source_alignment"]
        require(alignment["source_artifact_sha256"] == SHA, f"source SHA mismatch {diagnostic_id}")
        require(alignment["lesson_id"] in lesson_ids, f"lesson alignment invalid {diagnostic_id}")
    return seen, coverage

def parse_reviewed_at(value: str) -> None:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(parsed.tzinfo is not None, "reviewed_at must be timezone-aware")

def validate_review_records(skill_map: dict[str, dict], diagnostic_map: dict[str, dict]) -> tuple[set[str], set[str], list[str]]:
    manifest = load("teacher-review-manifest.json")
    require(manifest["schema_version"] == "1.0.0", "teacher review manifest schema mismatch")
    require(manifest["source_artifact_sha256"] == SHA, "teacher review manifest source SHA mismatch")
    require(manifest["required_reviewer_role"] == REQUIRED_ROLE, "teacher review role mismatch")
    require(manifest["human_attestation_required"] is True, "human attestation policy changed")
    require(manifest["review_origin_required"] == "human_teacher_review", "review origin policy changed")

    records_dir = DATA / "teacher-review-records"
    record_files = sorted(records_dir.glob("*.json")) if records_dir.exists() else []
    manifest_entries = manifest["records"]
    require(len(manifest_entries) == len(record_files), "teacher review manifest/record count mismatch")

    seen_review_ids: set[str] = set()
    record_paths: list[str] = []
    latest_skill_decision: dict[str, str] = {}
    latest_diagnostic_decision: dict[str, str] = {}

    manifest_ids = [entry["review_id"] for entry in manifest_entries]
    require(len(manifest_ids) == len(set(manifest_ids)), "duplicate review_id in manifest")

    expected_record_paths = {
        entry["record_path"]
        for entry in manifest_entries
    }
    actual_record_paths = {
        f"teacher-review-records/{path.name}"
        for path in record_files
    }
    require(expected_record_paths == actual_record_paths, "teacher review manifest/record paths mismatch")

    for entry in manifest_entries:
        review_id = entry["review_id"]
        relative_path = entry["record_path"]
        require(relative_path.startswith("teacher-review-records/"), f"unsafe review record path {review_id}")
        path = DATA / relative_path
        require(path.is_file(), f"review record file missing {review_id}")

        with path.open("r", encoding="utf-8") as handle:
            record = json.load(handle)

        require(record["review_id"] == review_id, f"manifest review id mismatch {review_id}")
        require(REVIEW_ID_RE.fullmatch(review_id) is not None, f"invalid review id {review_id}")
        require(review_id not in seen_review_ids, f"duplicate review record {review_id}")
        seen_review_ids.add(review_id)
        require(record["schema_version"] == "1.0.0", f"review schema mismatch {review_id}")
        require(record["review_origin"] == "human_teacher_review", f"non-human review origin {review_id}")
        require(record["human_attestation"] is True, f"missing human attestation {review_id}")
        require(record["source_artifact_sha256"] == SHA, f"review source SHA mismatch {review_id}")
        parse_reviewed_at(record["reviewed_at"])

        reviewer = record["reviewer"]
        require(reviewer["reviewer_role"] == REQUIRED_ROLE, f"unqualified reviewer role {review_id}")
        require(str(reviewer["reviewer_id"]).strip(), f"missing reviewer_id {review_id}")
        require(str(reviewer["reviewer_name"]).strip(), f"missing reviewer_name {review_id}")
        evidence = reviewer["qualification_evidence"]
        require(evidence["kind"] in {"school_employment", "teaching_credential", "institutional_attestation", "other_verifiable"}, f"invalid qualification kind {review_id}")
        require(len(str(evidence["reference"]).strip()) >= 3, f"missing qualification reference {review_id}")

        require(entry["reviewed_at"] == record["reviewed_at"], f"manifest reviewed_at mismatch {review_id}")
        require(entry["reviewer_id"] == reviewer["reviewer_id"], f"manifest reviewer_id mismatch {review_id}")
        require(entry["reviewer_role"] == reviewer["reviewer_role"], f"manifest reviewer_role mismatch {review_id}")
        require(entry["skill_decision_count"] == len(record["skill_decisions"]), f"manifest skill decision count mismatch {review_id}")
        require(entry["diagnostic_decision_count"] == len(record["diagnostic_decisions"]), f"manifest diagnostic decision count mismatch {review_id}")

        for kind, decisions, target_map, latest_map in (
            ("skill", record["skill_decisions"], skill_map, latest_skill_decision),
            ("diagnostic", record["diagnostic_decisions"], diagnostic_map, latest_diagnostic_decision),
        ):
            ids = [decision["id"] for decision in decisions]
            require(len(ids) == len(set(ids)), f"duplicate {kind} decisions in {review_id}")
            for decision in decisions:
                item_id = decision["id"]
                require(item_id in target_map, f"unknown {kind} {item_id} in {review_id}")
                require(decision["decision"] in {"accept", "revise", "reject"}, f"invalid {kind} decision {item_id}")
                require(len(str(decision["rationale"]).strip()) >= 8, f"short rationale for {item_id}")
                checklist = decision["checklist"]
                require(set(checklist) == CHECKLIST, f"incomplete checklist for {item_id}")
                require(all(isinstance(checklist[key], bool) for key in CHECKLIST), f"non-boolean checklist for {item_id}")
                if decision["decision"] == "accept":
                    require(all(checklist[key] for key in CHECKLIST), f"accepted item has failed checklist {item_id}")
                latest_map[item_id] = decision["decision"]

        record_paths.append(relative_path)

    accepted_skill_evidence = {
        item_id for item_id, decision in latest_skill_decision.items()
        if decision == "accept"
    }
    accepted_diagnostic_evidence = {
        item_id for item_id, decision in latest_diagnostic_decision.items()
        if decision == "accept"
    }

    accepted_skills = {item_id for item_id, item in skill_map.items() if item["review_status"] == "accepted"}
    accepted_diagnostics = {item_id for item_id, item in diagnostic_map.items() if item["review_status"] == "accepted"}

    require(accepted_skills == accepted_skill_evidence, "accepted skills and latest qualified teacher decisions do not match")
    require(accepted_diagnostics == accepted_diagnostic_evidence, "accepted diagnostics and latest qualified teacher decisions do not match")
    require(manifest["accepted_skill_count"] == len(accepted_skills), "manifest accepted skill count mismatch")
    require(manifest["accepted_diagnostic_count"] == len(accepted_diagnostics), "manifest accepted diagnostic count mismatch")

    for skill_id in accepted_skills:
        for prerequisite_id in skill_map[skill_id]["prerequisite_ids"]:
            require(prerequisite_id in accepted_skills, f"accepted skill lacks accepted prerequisite: {skill_id} -> {prerequisite_id}")

    for diagnostic_id in accepted_diagnostics:
        for skill_id in diagnostic_map[diagnostic_id]["skill_ids"]:
            require(skill_id in accepted_skills, f"accepted diagnostic links to unaccepted skill: {diagnostic_id} -> {skill_id}")

    return accepted_skills, accepted_diagnostics, record_paths

def main() -> int:
    source = load("official-source.json")
    toc = load("official-toc.json")
    contract = load("graph-contract.json")
    skills_doc = load("skills.json")
    mis_doc = load("misconceptions.json")
    diag1 = load("diagnostics-ch01.json")
    diag23 = load("diagnostics-ch02-ch03.json")
    diag456 = load("diagnostics-ch04-ch06.json")
    review1 = load("teacher-review-ch01.json")
    review23 = load("teacher-review-ch02-ch03.json")
    review456 = load("teacher-review-ch04-ch06.json")

    require(source["artifact_sha256"] == SHA, "source SHA changed")
    require(source["observed_book_code"] == "805", "book code changed")
    require(source["observed_publication_year"] == "1404", "publication year changed")
    require(contract["milestone_state"] == "source_contract_ready", "source contract not ready")
    require(contract["completion_thresholds"]["accepted_skill_min"] == 80, "M1 minimum changed")
    require(contract["completion_thresholds"]["accepted_skill_max"] == 150, "M1 maximum changed")
    require(contract["completion_thresholds"]["requires_teacher_review"] is True, "teacher-review gate changed")

    lesson_ids = {lesson["id"] for chapter in toc["chapters"] for lesson in chapter["lessons"]}
    skills = skills_doc["skills"]
    require(len(skills) == 98, f"expected 98 skills, found {len(skills)}")
    require(skills_doc["source_aligned_skill_count"] == 98, "source-aligned metadata mismatch")
    require(0 <= skills_doc["accepted_skill_count"] <= 98, "accepted skill metadata is out of range")

    skill_ids = set()
    skill_map = {}
    chapter_counts = defaultdict(int)
    for skill in skills:
        skill_id = skill["id"]
        require(SKILL_RE.fullmatch(skill_id), f"invalid skill id {skill_id}")
        require(skill_id not in skill_ids, f"duplicate skill {skill_id}")
        skill_ids.add(skill_id)
        skill_map[skill_id] = skill
        chapter_counts[skill["chapter_id"]] += 1
        require(skill["review_status"] in {"source-aligned", "accepted"}, f"invalid skill review status {skill_id}")
        require(skill["mastery_evidence"], f"missing mastery evidence {skill_id}")
        require(1 <= skill["difficulty_band"] <= 5, f"difficulty invalid {skill_id}")
        alignment = skill["source_alignment"]
        require(alignment["authority"] == "chap.sch.ir", f"authority mismatch {skill_id}")
        require(alignment["book_code"] == "805" and alignment["publication_year"] == "1404", f"source metadata mismatch {skill_id}")
        require(alignment["source_artifact_sha256"] == SHA, f"source SHA mismatch {skill_id}")
        require(alignment["lesson_id"] in lesson_ids, f"unverified lesson {skill_id}")

    require(dict(chapter_counts) == EXPECTED, f"chapter counts mismatch: {dict(chapter_counts)}")
    validate_dag(skills)
    require(skills_doc["accepted_skill_count"] == sum(1 for skill in skills if skill["review_status"] == "accepted"), "accepted skill metadata mismatch")

    cluster_counts = {cluster["chapter_id"]: cluster["skill_count"] for cluster in skills_doc["clusters"]}
    for chapter_id, expected_count in EXPECTED.items():
        require(cluster_counts.get(chapter_id) == expected_count, f"cluster metadata mismatch for {chapter_id}")

    misconceptions = mis_doc["misconceptions"]
    require(len(misconceptions) == 72, f"expected 72 misconceptions, found {len(misconceptions)}")
    require(mis_doc["misconception_count"] == 72, "misconception metadata mismatch")
    mis_ids = set()
    for misconception in misconceptions:
        misconception_id = misconception["id"]
        require(MIS_RE.fullmatch(misconception_id), f"invalid misconception {misconception_id}")
        require(misconception_id not in mis_ids, f"duplicate misconception {misconception_id}")
        mis_ids.add(misconception_id)
        require(misconception["review_status"] == "source-aligned", f"misconception review status changed unexpectedly {misconception_id}")
    for skill in skills:
        for misconception_id in skill["misconception_ids"]:
            require(misconception_id in mis_ids, f"{skill['id']} references missing {misconception_id}")

    d1 = diag1["diagnostics"]
    d23 = diag23["diagnostics"]
    d456 = diag456["diagnostics"]
    require(len(d1) == 20, "Chapter 1 diagnostics changed")
    require(len(d23) == 34, "Chapters 2-3 diagnostics changed")
    require(len(d456) == 44, "Chapters 4-6 diagnostics changed")

    seen1, cov1 = validate_diagnostic_items(d1, skill_ids, mis_ids, lesson_ids)
    seen23, cov23 = validate_diagnostic_items(d23, skill_ids, mis_ids, lesson_ids)
    seen456, cov456 = validate_diagnostic_items(d456, skill_ids, mis_ids, lesson_ids)
    require(seen1.isdisjoint(seen23), "diagnostic IDs overlap 1/23")
    require(seen1.isdisjoint(seen456), "diagnostic IDs overlap 1/456")
    require(seen23.isdisjoint(seen456), "diagnostic IDs overlap 23/456")

    diagnostic_map = {item["id"]: item for item in d1 + d23 + d456}

    require(review1["status"] == "pending_teacher_review", "Chapter 1 review queue state changed")
    require(review23["status"] == "pending_teacher_review", "Chapters 2-3 review queue state changed")
    require(review456["status"] == "pending_teacher_review", "Chapters 4-6 review queue state changed")
    require(review1["required_reviewer_role"] == REQUIRED_ROLE, "Chapter 1 reviewer role mismatch")
    require(review23["required_reviewer_role"] == REQUIRED_ROLE, "Chapters 2-3 reviewer role mismatch")
    require(review456["required_reviewer_role"] == REQUIRED_ROLE, "Chapters 4-6 reviewer role mismatch")

    accepted_skills, accepted_diagnostics, review_records = validate_review_records(skill_map, diagnostic_map)

    accepted_count = len(accepted_skills)
    parent_m1_ready = 80 <= accepted_count <= 150

    print("M1.4 qualified teacher review contract validation: PASS")
    print("Total source-aligned skills: 98")
    print(f"Accepted skills: {accepted_count}")
    print(f"Accepted diagnostics: {len(accepted_diagnostics)}")
    print(f"Qualified teacher review records: {len(review_records)}")
    print("Prerequisite DAG: acyclic")
    print("Accepted prerequisite closure: PASS")
    print("Accepted evidence linkage: PASS")
    print("LLM/automation human-attestation substitution: NOT PERMITTED")
    print(f"Parent M1 acceptance threshold reached: {'YES' if parent_m1_ready else 'NO'}")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"M1.4 validation: FAIL - {exc}", file=sys.stderr)
        raise
