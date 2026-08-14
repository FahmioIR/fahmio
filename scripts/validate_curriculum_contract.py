from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from collections import defaultdict, deque

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "curriculum" / "ir" / "math" / "g8"

EXPECTED_SHA = "9614B7B431F5591333F2AF87E7D2878C7BB839588BFFBF8FFE0E65D39B04A758"
EXPECTED_BOOK_CODE = "805"
EXPECTED_PUBLICATION_YEAR = "1404"
EXPECTED_CHAPTER = "IR-MATH-G8-CH-01"

SKILL_RE = re.compile(r"^IR-MATH-G8-[A-Z]{2,8}-[0-9]{3}$")
MIS_RE = re.compile(r"^IR-MATH-G8-MIS-[0-9]{3}$")
DIAG_RE = re.compile(r"^IR-MATH-G8-DIAG-CH[0-9]{2}-[0-9]{3}$")
LESSON_RE = re.compile(r"^IR-MATH-G8-CH-[0-9]{2}-LS-[0-9]{2}$")


def load(name: str):
    with (DATA / name).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def validate_dag(skills: list[dict]) -> None:
    ids = {skill["id"] for skill in skills}
    indegree = {sid: 0 for sid in ids}
    edges: dict[str, list[str]] = defaultdict(list)

    for skill in skills:
        sid = skill["id"]
        prereqs = skill["prerequisite_ids"]
        require(len(prereqs) == len(set(prereqs)), f"duplicate prerequisite in {sid}")

        for prereq in prereqs:
            require(prereq in ids, f"missing prerequisite {prereq} referenced by {sid}")
            require(prereq != sid, f"self prerequisite in {sid}")
            edges[prereq].append(sid)
            indegree[sid] += 1

    queue = deque(sorted(sid for sid, degree in indegree.items() if degree == 0))
    visited = 0

    while queue:
        current = queue.popleft()
        visited += 1

        for child in edges[current]:
            indegree[child] -= 1
            if indegree[child] == 0:
                queue.append(child)

    require(visited == len(ids), "skill prerequisite graph contains a cycle")


def main() -> int:
    source = load("official-source.json")
    toc = load("official-toc.json")
    contract = load("graph-contract.json")
    skills_doc = load("skills.json")
    misconceptions_doc = load("misconceptions.json")
    diagnostics_doc = load("diagnostics-ch01.json")
    teacher_review = load("teacher-review-ch01.json")

    require(source["source_status"] == "offline_official_artifact_verified", "source status mismatch")
    require(source["artifact_sha256"] == EXPECTED_SHA, "source SHA mismatch")
    require(source["observed_book_code"] == EXPECTED_BOOK_CODE, "book code mismatch")
    require(source["observed_publication_year"] == EXPECTED_PUBLICATION_YEAR, "publication year mismatch")

    require(toc["source_artifact_sha256"] == EXPECTED_SHA, "TOC source SHA mismatch")
    require(toc["chapter_count"] == 9, "TOC chapter count changed")
    require(toc["lesson_count"] == 34, "TOC lesson count changed")

    all_lessons = {}
    for chapter in toc["chapters"]:
        for lesson in chapter["lessons"]:
            all_lessons[lesson["id"]] = (chapter["id"], lesson["title_fa"])

    chapter1_lessons = {
        lid for lid, (chapter_id, _) in all_lessons.items()
        if chapter_id == EXPECTED_CHAPTER
    }
    require(len(chapter1_lessons) == 4, "Chapter 1 must contain four verified lessons")

    require(contract["milestone_state"] == "source_contract_ready", "M1.0 source contract is not ready")
    thresholds = contract["completion_thresholds"]
    require(thresholds["accepted_skill_min"] == 80, "M1 accepted skill minimum changed")
    require(thresholds["accepted_skill_max"] == 150, "M1 accepted skill maximum changed")
    require(thresholds["requires_teacher_review"] is True, "teacher review gate changed")

    skills = skills_doc["skills"]
    misconceptions = misconceptions_doc["misconceptions"]
    diagnostics = diagnostics_doc["diagnostics"]

    require(skills_doc["status"] == "m1_in_progress", "skills status must be m1_in_progress")
    require(skills_doc["cluster"]["chapter_id"] == EXPECTED_CHAPTER, "cluster chapter mismatch")
    require(skills_doc["cluster"]["source_artifact_sha256"] == EXPECTED_SHA, "cluster source SHA mismatch")
    require(len(skills) == 20, f"M1.1 requires exactly 20 skills, found {len(skills)}")
    require(skills_doc["cluster"]["skill_count"] == len(skills), "cluster skill count metadata mismatch")

    skill_ids = set()

    for skill in skills:
        sid = skill["id"]
        require(SKILL_RE.fullmatch(sid) is not None, f"invalid skill id: {sid}")
        require(sid not in skill_ids, f"duplicate skill id: {sid}")
        skill_ids.add(sid)

        require(skill["chapter_id"] == EXPECTED_CHAPTER, f"wrong chapter for {sid}")
        require(skill["review_status"] == "source-aligned", f"{sid} must await teacher review")
        require(1 <= skill["difficulty_band"] <= 5, f"invalid difficulty for {sid}")
        require(len(skill["mastery_evidence"]) >= 1, f"missing mastery evidence for {sid}")
        require(all(item.strip() for item in skill["mastery_evidence"]), f"blank mastery evidence for {sid}")

        alignment = skill["source_alignment"]
        require(alignment["authority"] == "chap.sch.ir", f"authority mismatch for {sid}")
        require(alignment["book_code"] == EXPECTED_BOOK_CODE, f"book code mismatch for {sid}")
        require(alignment["publication_year"] == EXPECTED_PUBLICATION_YEAR, f"publication year mismatch for {sid}")
        require(alignment["source_artifact_sha256"] == EXPECTED_SHA, f"source SHA mismatch for {sid}")
        require(alignment["chapter_id"] == EXPECTED_CHAPTER, f"source chapter mismatch for {sid}")
        require(alignment["lesson_id"] in chapter1_lessons, f"unverified lesson alignment for {sid}")
        require(alignment["reference_scope"] in {"chapter", "lesson", "concept"}, f"invalid reference scope for {sid}")

    validate_dag(skills)

    require(misconceptions_doc["status"] == "m1_in_progress", "misconception status mismatch")
    require(len(misconceptions) == 18, f"M1.1 requires exactly 18 misconceptions, found {len(misconceptions)}")

    mis_ids = set()

    for misconception in misconceptions:
        mid = misconception["id"]
        require(MIS_RE.fullmatch(mid) is not None, f"invalid misconception id: {mid}")
        require(mid not in mis_ids, f"duplicate misconception id: {mid}")
        mis_ids.add(mid)
        require(misconception["review_status"] == "source-aligned", f"{mid} must await teacher review")
        require(len(misconception["diagnostic_evidence"]) >= 1, f"missing diagnostic evidence for {mid}")
        require(bool(misconception["observable_pattern_fa"].strip()), f"blank observable pattern for {mid}")

    for skill in skills:
        for mid in skill["misconception_ids"]:
            require(mid in mis_ids, f"skill {skill['id']} references missing misconception {mid}")

    require(diagnostics_doc["status"] == "draft_independently_authored", "diagnostic status mismatch")
    require(diagnostics_doc["source_artifact_sha256"] == EXPECTED_SHA, "diagnostic source SHA mismatch")
    require(len(diagnostics) == 20, f"M1.1 requires exactly 20 diagnostics, found {len(diagnostics)}")
    require(diagnostics_doc["item_count"] == len(diagnostics), "diagnostic item count metadata mismatch")

    diagnostic_ids = set()
    skill_coverage = defaultdict(int)

    for item in diagnostics:
        did = item["id"]
        require(DIAG_RE.fullmatch(did) is not None, f"invalid diagnostic id: {did}")
        require(did not in diagnostic_ids, f"duplicate diagnostic id: {did}")
        diagnostic_ids.add(did)

        require(item["authorship"] == "independently_authored", f"authorship mismatch for {did}")
        require(item["review_status"] == "draft", f"diagnostic {did} must remain draft")
        require(len(item["options_fa"]) == 4, f"diagnostic {did} must have exactly four options")
        require(len(set(item["options_fa"])) == 4, f"diagnostic {did} options are not unique")
        require(0 <= item["correct_option_index"] < 4, f"invalid correct option index for {did}")
        require(bool(item["prompt_fa"].strip()), f"blank prompt for {did}")

        for sid in item["skill_ids"]:
            require(sid in skill_ids, f"diagnostic {did} references missing skill {sid}")
            skill_coverage[sid] += 1

        for mid in item["misconception_ids"]:
            require(mid in mis_ids, f"diagnostic {did} references missing misconception {mid}")

        alignment = item["source_alignment"]
        require(alignment["source_artifact_sha256"] == EXPECTED_SHA, f"diagnostic source SHA mismatch for {did}")
        require(alignment["lesson_id"] in chapter1_lessons, f"diagnostic lesson alignment invalid for {did}")

    uncovered = sorted(sid for sid in skill_ids if skill_coverage[sid] == 0)
    require(not uncovered, f"skills without diagnostic coverage: {uncovered}")

    require(teacher_review["status"] == "pending_teacher_review", "teacher review queue must remain pending")
    require(set(teacher_review["skill_ids"]) == skill_ids, "teacher review skill queue mismatch")
    require(set(teacher_review["diagnostic_ids"]) == diagnostic_ids, "teacher review diagnostic queue mismatch")
    require(len(teacher_review["checklist"]) >= 7, "teacher review checklist is incomplete")

    accepted_count = sum(1 for skill in skills if skill["review_status"] == "accepted")
    require(accepted_count == 0, "M1.1 must not pre-accept skills before teacher review")

    print("M1.1 Chapter 1 curriculum cluster validation: PASS")
    print(f"Skills: {len(skills)} source-aligned / 0 accepted")
    print(f"Misconceptions: {len(misconceptions)}")
    print(f"Diagnostics: {len(diagnostics)} independently authored")
    print(f"Diagnostic skill coverage: {len(skill_coverage)}/{len(skill_ids)}")
    print("Prerequisite DAG: acyclic")
    print("Teacher review: pending")
    print("Parent M1 completion: NOT YET - requires 80-150 accepted skills")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"M1.1 Chapter 1 curriculum cluster validation: FAIL - {exc}", file=sys.stderr)
        raise