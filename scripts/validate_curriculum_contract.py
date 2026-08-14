from __future__ import annotations
import json, re, sys
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "curriculum" / "ir" / "math" / "g8"
SHA = "9614B7B431F5591333F2AF87E7D2878C7BB839588BFFBF8FFE0E65D39B04A758"
EXPECTED = {"IR-MATH-G8-CH-01": 20, "IR-MATH-G8-CH-02": 12, "IR-MATH-G8-CH-03": 22}
SKILL_RE = re.compile(r"^IR-MATH-G8-[A-Z]{2,8}-[0-9]{3}$")
MIS_RE = re.compile(r"^IR-MATH-G8-MIS-[0-9]{3}$")
DIAG_RE = re.compile(r"^IR-MATH-G8-DIAG-CH[0-9]{2}-[0-9]{3}$")

def load(name):
    with (DATA / name).open("r", encoding="utf-8") as f:
        return json.load(f)

def require(cond, msg):
    if not cond:
        raise AssertionError(msg)

def validate_dag(skills):
    ids = {s["id"] for s in skills}
    indegree = {sid: 0 for sid in ids}
    edges = defaultdict(list)
    for s in skills:
        sid = s["id"]
        pre = s["prerequisite_ids"]
        require(len(pre) == len(set(pre)), f"duplicate prerequisite in {sid}")
        for p in pre:
            require(p in ids, f"missing prerequisite {p} for {sid}")
            require(p != sid, f"self prerequisite in {sid}")
            edges[p].append(sid)
            indegree[sid] += 1
    q = deque(sorted(k for k,v in indegree.items() if v == 0))
    seen = 0
    while q:
        x = q.popleft()
        seen += 1
        for y in edges[x]:
            indegree[y] -= 1
            if indegree[y] == 0:
                q.append(y)
    require(seen == len(ids), "prerequisite graph contains a cycle")

def validate_diag(items, skill_ids, mis_ids, lesson_ids):
    seen, coverage = set(), defaultdict(int)
    for d in items:
        did = d["id"]
        require(DIAG_RE.fullmatch(did), f"invalid diagnostic id {did}")
        require(did not in seen, f"duplicate diagnostic {did}")
        seen.add(did)
        require(d["authorship"] == "independently_authored", f"authorship mismatch {did}")
        require(d["review_status"] == "draft", f"diagnostic not draft {did}")
        require(len(d["options_fa"]) == 4 and len(set(d["options_fa"])) == 4, f"options invalid {did}")
        require(0 <= d["correct_option_index"] < 4, f"correct index invalid {did}")
        for sid in d["skill_ids"]:
            require(sid in skill_ids, f"{did} missing skill {sid}")
            coverage[sid] += 1
        for mid in d["misconception_ids"]:
            require(mid in mis_ids, f"{did} missing misconception {mid}")
        a = d["source_alignment"]
        require(a["source_artifact_sha256"] == SHA, f"source SHA mismatch {did}")
        require(a["lesson_id"] in lesson_ids, f"lesson alignment invalid {did}")
    return seen, coverage

def main():
    source = load("official-source.json")
    toc = load("official-toc.json")
    contract = load("graph-contract.json")
    skills_doc = load("skills.json")
    mis_doc = load("misconceptions.json")
    diag1 = load("diagnostics-ch01.json")
    diag23 = load("diagnostics-ch02-ch03.json")
    review1 = load("teacher-review-ch01.json")
    review23 = load("teacher-review-ch02-ch03.json")

    require(source["artifact_sha256"] == SHA, "source SHA changed")
    require(source["observed_book_code"] == "805", "book code changed")
    require(source["observed_publication_year"] == "1404", "publication year changed")
    require(contract["milestone_state"] == "source_contract_ready", "source contract not ready")
    require(contract["completion_thresholds"]["accepted_skill_min"] == 80, "M1 minimum changed")
    require(contract["completion_thresholds"]["accepted_skill_max"] == 150, "M1 maximum changed")
    require(contract["completion_thresholds"]["requires_teacher_review"] is True, "teacher-review gate changed")

    lesson_ids = {l["id"] for c in toc["chapters"] for l in c["lessons"]}
    skills = skills_doc["skills"]
    require(len(skills) == 54, f"expected 54 skills, found {len(skills)}")
    require(skills_doc["source_aligned_skill_count"] == 54, "source-aligned metadata mismatch")
    require(skills_doc["accepted_skill_count"] == 0, "accepted metadata must be zero")

    skill_ids, chapter_counts = set(), defaultdict(int)
    for s in skills:
        sid = s["id"]
        require(SKILL_RE.fullmatch(sid), f"invalid skill id {sid}")
        require(sid not in skill_ids, f"duplicate skill {sid}")
        skill_ids.add(sid)
        chapter_counts[s["chapter_id"]] += 1
        require(s["review_status"] == "source-aligned", f"{sid} must await teacher review")
        require(s["mastery_evidence"], f"missing mastery evidence {sid}")
        require(1 <= s["difficulty_band"] <= 5, f"difficulty invalid {sid}")
        a = s["source_alignment"]
        require(a["authority"] == "chap.sch.ir", f"authority mismatch {sid}")
        require(a["book_code"] == "805" and a["publication_year"] == "1404", f"source metadata mismatch {sid}")
        require(a["source_artifact_sha256"] == SHA, f"source SHA mismatch {sid}")
        require(a["lesson_id"] in lesson_ids, f"unverified lesson {sid}")
    require(dict(chapter_counts) == EXPECTED, f"chapter counts mismatch: {dict(chapter_counts)}")
    validate_dag(skills)

    misconceptions = mis_doc["misconceptions"]
    require(len(misconceptions) == 42, f"expected 42 misconceptions, found {len(misconceptions)}")
    require(mis_doc["misconception_count"] == 42, "misconception metadata mismatch")
    mis_ids = set()
    for m in misconceptions:
        mid = m["id"]
        require(MIS_RE.fullmatch(mid), f"invalid misconception {mid}")
        require(mid not in mis_ids, f"duplicate misconception {mid}")
        mis_ids.add(mid)
        require(m["review_status"] == "source-aligned", f"{mid} must await teacher review")
    for s in skills:
        for mid in s["misconception_ids"]:
            require(mid in mis_ids, f"{s['id']} references missing {mid}")

    d1 = diag1["diagnostics"]
    d23 = diag23["diagnostics"]
    require(len(d1) == 20, "Chapter 1 diagnostics changed")
    require(len(d23) == 34, f"expected 34 new diagnostics, found {len(d23)}")
    seen1, cov1 = validate_diag(d1, skill_ids, mis_ids, lesson_ids)
    seen23, cov23 = validate_diag(d23, skill_ids, mis_ids, lesson_ids)
    require(seen1.isdisjoint(seen23), "diagnostic IDs overlap")

    new_ids = {s["id"] for s in skills if s["chapter_id"] in {"IR-MATH-G8-CH-02","IR-MATH-G8-CH-03"}}
    require(all(cov23[sid] > 0 for sid in new_ids), "new skill diagnostic coverage incomplete")
    require(review1["status"] == "pending_teacher_review", "Chapter 1 review state changed")
    require(review23["status"] == "pending_teacher_review", "M1.2 review must be pending")
    require(set(review23["skill_ids"]) == new_ids, "M1.2 teacher-review skill queue mismatch")
    require(set(review23["diagnostic_ids"]) == seen23, "M1.2 teacher-review diagnostic queue mismatch")
    require(sum(1 for s in skills if s["review_status"] == "accepted") == 0, "skills accepted before teacher review")

    print("M1.2 Chapters 2-3 curriculum expansion validation: PASS")
    print("Chapter 1 skills: 20")
    print("Chapter 2 skills: 12")
    print("Chapter 3 skills: 22")
    print("Total source-aligned skills: 54")
    print("Accepted skills: 0")
    print("Total misconceptions: 42")
    print("New diagnostics: 34 independently authored")
    print("Prerequisite DAG: acyclic")
    print("Teacher review: pending")
    print("Parent M1 completion: NOT YET")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"M1.2 validation: FAIL - {exc}", file=sys.stderr)
        raise
