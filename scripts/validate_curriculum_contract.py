from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "curriculum" / "ir" / "math" / "g8"

CHAPTER_RE = re.compile(r"^IR-MATH-G8-CH-[0-9]{2}$")
BLOCKED_SOURCE_STATES = {
    "tls_certificate_expired",
    "upstream_502",
    "secure_fetch_failed",
}


def load(name: str):
    with (DATA / name).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> int:
    source = load("official-source.json")
    contract = load("graph-contract.json")
    skills = load("skills.json")
    misconceptions = load("misconceptions.json")

    require(source["authority_portal"] == "chap.sch.ir", "authority portal changed")
    require(source["source_status"] in BLOCKED_SOURCE_STATES, "blocked source state is invalid")
    require(source["live_verified"] is False, "blocked source must not be live_verified")
    require(source["page_sha256"] is None, "blocked source must not claim page hash")
    require(source["observed_book_code"] is None, "blocked source must not claim book code")
    require(source["observed_school_year"] is None, "blocked source must not claim school year")
    require(
        source["retention_policy"] == "metadata-and-hashes-only",
        "source retention policy changed",
    )

    require(
        contract["milestone_state"] == "blocked_on_official_source",
        "M1.0 must remain blocked until source verification",
    )

    slots = contract["chapter_slots"]
    require(len(slots) == 9, "exactly nine chapter slots are required")
    seen = set()

    for slot in slots:
        require(CHAPTER_RE.fullmatch(slot["id"]) is not None, f"invalid chapter id: {slot['id']}")
        require(slot["id"] not in seen, f"duplicate chapter id: {slot['id']}")
        require(slot["title_fa"] is None, f"blocked state must not claim title: {slot['id']}")
        require(
            slot["verification_status"] == "pending_official_toc_verification",
            f"chapter must remain pending: {slot['id']}",
        )
        seen.add(slot["id"])

    require(skills["skills"] == [], "blocked state must contain zero skills")
    require(misconceptions["misconceptions"] == [], "blocked state must contain zero misconceptions")

    thresholds = contract["completion_thresholds"]
    require(thresholds["accepted_skill_min"] == 80, "accepted skill minimum changed")
    require(thresholds["accepted_skill_max"] == 150, "accepted skill maximum changed")
    require(thresholds["requires_teacher_review"] is True, "teacher-review gate changed")
    require(
        thresholds["requires_live_verified_official_source"] is True,
        "live official-source gate changed",
    )

    print("Curriculum blocked-state contract validation: PASS")
    print(f"Source status: {source['source_status']}")
    print("Live verified: false")
    print(f"Chapter slots pending verification: {len(slots)}")
    print("Skills: 0")
    print("Misconceptions: 0")
    print("Merge/release gate: BLOCKED")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Curriculum blocked-state contract validation: FAIL — {exc}", file=sys.stderr)
        raise