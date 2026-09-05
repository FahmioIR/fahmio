import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TARGETS = [
    ("quran/g1", 8),
    ("persian/g1", 22),
    ("persian-writing/g1", 22),
]

for rel, expected in TARGETS:
    base = ROOT / "data" / "curriculum" / "ir" / rel
    structure = json.loads((base / "official-structure.json").read_text(encoding="utf-8"))
    graph = json.loads((base / "learning-graph.json").read_text(encoding="utf-8"))
    assessment = json.loads((base / "assessment-pack.json").read_text(encoding="utf-8"))
    review = json.loads((base / "review-manifest-engineering.json").read_text(encoding="utf-8"))

    sections = structure["sections"]
    skills = graph["skills"]
    section_ids = {s["id"] for s in sections}
    skill_ids = {s["id"] for s in skills}

    assert len(sections) == expected, (rel, "section count")
    assert graph["section_count"] == expected, (rel, "graph section count")
    assert graph["skill_count"] == expected, (rel, "skill count")
    assert graph["coverage"]["section_coverage_percent"] == 100, (rel, "coverage")
    assert graph["activation_allowed"] is False, (rel, "graph activation")
    assert assessment["activation_allowed"] is False, (rel, "assessment activation")
    assert assessment["skill_coverage_percent"] == 100, (rel, "assessment coverage")
    assert review["automatic_acceptance_allowed"] is False, (rel, "automatic acceptance")
    assert review["activation_allowed"] is False, (rel, "review activation")

    for skill in skills:
        assert set(skill["section_ids"]).issubset(section_ids), (rel, skill["id"], "section reference")
        for prereq in skill.get("prerequisite_skill_ids", []):
            assert prereq in skill_ids, (rel, skill["id"], "prerequisite")

    blueprint_key = "blueprints" if "blueprints" in assessment else "skill_blueprints"
    covered = {item["skill_id"] for item in assessment[blueprint_key]}
    assert covered == skill_ids, (rel, "assessment skill coverage")

print("Grade 1 Quran/Persian/Writing engineering packs: PASS")
