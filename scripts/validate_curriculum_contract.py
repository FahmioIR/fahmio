from __future__ import annotations

import json
import re
import sys
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "curriculum" / "ir" / "math" / "g8"
SHA = "9614B7B431F5591333F2AF87E7D2878C7BB839588BFFBF8FFE0E65D39B04A758"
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

def validate_diag(items, skill_ids, mis_ids, lesson_ids):
    seen = set()
    coverage = defaultdict(int)
    for diagnostic in items:
        diagnostic_id = diagnostic["id"]
        require(DIAG_RE.fullmatch(diagnostic_id), f"invalid diagnostic id {diagnostic_id}")
        require(diagnostic_id not in seen, f"duplicate diagnostic {diagnostic_id}")
        seen.add(diagnostic_id)
        require(diagnostic["authorship"] == "independently_authored", f"authorship mismatch {diagnostic_id}")
        require(diagnostic["review_status"] == "draft", f"diagnostic not draft {diagnostic_id}")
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
    require(skills_doc["accepted_skill_count"] == 0, "accepted metadata must be zero")

    skill_ids = set()
    chapter_counts = defaultdict(int)
    for skill in skills:
        skill_id = skill["id"]
        require(SKILL_RE.fullmatch(skill_id), f"invalid skill id {skill_id}")
        require(skill_id not in skill_ids, f"duplicate skill {skill_id}")
        skill_ids.add(skill_id)
        chapter_counts[skill["chapter_id"]] += 1
        require(skill["review_status"] == "source-aligned", f"{skill_id} must await teacher review")
        require(skill["mastery_evidence"], f"missing mastery evidence {skill_id}")
        require(1 <= skill["difficulty_band"] <= 5, f"difficulty invalid {skill_id}")
        alignment = skill["source_alignment"]
        require(alignment["authority"] == "chap.sch.ir", f"authority mismatch {skill_id}")
        require(alignment["book_code"] == "805" and alignment["publication_year"] == "1404", f"source metadata mismatch {skill_id}")
        require(alignment["source_artifact_sha256"] == SHA, f"source SHA mismatch {skill_id}")
        require(alignment["lesson_id"] in lesson_ids, f"unverified lesson {skill_id}")

    require(dict(chapter_counts) == EXPECTED, f"chapter counts mismatch: {dict(chapter_counts)}")
    validate_dag(skills)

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
        require(misconception["review_status"] == "source-aligned", f"{misconception_id} must await teacher review")
    for skill in skills:
        for misconception_id in skill["misconception_ids"]:
            require(misconception_id in mis_ids, f"{skill['id']} references missing {misconception_id}")

    d1 = diag1["diagnostics"]
    d23 = diag23["diagnostics"]
    d456 = diag456["diagnostics"]
    require(len(d1) == 20, "Chapter 1 diagnostics changed")
    require(len(d23) == 34, "Chapters 2-3 diagnostics changed")
    require(len(d456) == 44, f"expected 44 new diagnostics, found {len(d456)}")

    seen1, cov1 = validate_diag(d1, skill_ids, mis_ids, lesson_ids)
    seen23, cov23 = validate_diag(d23, skill_ids, mis_ids, lesson_ids)
    seen456, cov456 = validate_diag(d456, skill_ids, mis_ids, lesson_ids)
    require(seen1.isdisjoint(seen23), "diagnostic IDs overlap 1/23")
    require(seen1.isdisjoint(seen456), "diagnostic IDs overlap 1/456")
    require(seen23.isdisjoint(seen456), "diagnostic IDs overlap 23/456")

    new_ids = {skill["id"] for skill in skills if skill["chapter_id"] in {"IR-MATH-G8-CH-04","IR-MATH-G8-CH-05","IR-MATH-G8-CH-06"}}
    require(len(new_ids) == 44, "M1.3 skill set size mismatch")
    require(all(cov456[skill_id] > 0 for skill_id in new_ids), "M1.3 skill diagnostic coverage incomplete")

    require(review1["status"] == "pending_teacher_review", "Chapter 1 review state changed")
    require(review23["status"] == "pending_teacher_review", "M1.2 review state changed")
    require(review456["status"] == "pending_teacher_review", "M1.3 review must be pending")
    require(set(review456["skill_ids"]) == new_ids, "M1.3 teacher-review skill queue mismatch")
    require(set(review456["diagnostic_ids"]) == seen456, "M1.3 teacher-review diagnostic queue mismatch")
    require(sum(1 for skill in skills if skill["review_status"] == "accepted") == 0, "skills accepted before teacher review")

    print("M1.3 Chapters 4-6 curriculum expansion validation: PASS")
    print("Chapter 1 skills: 20")
    print("Chapter 2 skills: 12")
    print("Chapter 3 skills: 22")
    print("Chapter 4 skills: 16")
    print("Chapter 5 skills: 12")
    print("Chapter 6 skills: 16")
    print("Total source-aligned skills: 98")
    print("Accepted skills: 0")
    print("Total misconceptions: 72")
    print("New diagnostics: 44 independently authored")
    print("Prerequisite DAG: acyclic")
    print("Source-aligned graph threshold: CROSSED (98 >= 80)")
    print("Teacher review: pending")
    print("Parent M1 completion: NOT YET - accepted skill count remains 0")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"M1.3 validation: FAIL - {exc}", file=sys.stderr)
        raise
