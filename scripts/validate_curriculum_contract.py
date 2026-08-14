from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "curriculum" / "ir" / "math" / "g8"

EXPECTED_SHA = "9614B7B431F5591333F2AF87E7D2878C7BB839588BFFBF8FFE0E65D39B04A758"
EXPECTED_BOOK_CODE = "805"
EXPECTED_PUBLICATION_YEAR = "1404"

CHAPTER_RE = re.compile(r"^IR-MATH-G8-CH-[0-9]{2}$")
LESSON_RE = re.compile(r"^IR-MATH-G8-CH-[0-9]{2}-LS-[0-9]{2}$")


def load(name: str):
    with (DATA / name).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> int:
    source = load("official-source.json")
    toc = load("official-toc.json")
    contract = load("graph-contract.json")
    skills = load("skills.json")
    misconceptions = load("misconceptions.json")

    require(source["source_status"] == "offline_official_artifact_verified", "source status mismatch")
    require(source["source_acceptance_mode"] == "hash_locked_offline_official_artifact", "source mode mismatch")
    require(source["offline_artifact_verified"] is True, "offline artifact must be verified")
    require(source["live_verified"] is False, "live source must remain unverified while TLS is expired")
    require(source["live_portal_transport_status"] == "tls_certificate_expired", "TLS incident state changed")
    require(source["artifact_sha256"] == EXPECTED_SHA, "source artifact SHA mismatch")
    require(source["artifact_byte_length"] == 7747219, "source artifact byte length mismatch")
    require(source["artifact_pdf_page_count"] == 160, "source artifact page count mismatch")
    require(source["observed_book_code"] == EXPECTED_BOOK_CODE, "book code mismatch")
    require(source["observed_publication_year"] == EXPECTED_PUBLICATION_YEAR, "publication year mismatch")
    require(source["observed_print_edition"] == "12", "print edition mismatch")
    require(source["artifact_retention"] == "external-only-not-committed", "artifact retention policy changed")
    require(source["page_sha256"] is None, "live page hash must remain absent")

    require(toc["source_artifact_sha256"] == EXPECTED_SHA, "TOC source hash mismatch")
    require(toc["book_code"] == EXPECTED_BOOK_CODE, "TOC book code mismatch")
    require(toc["publication_year"] == EXPECTED_PUBLICATION_YEAR, "TOC publication year mismatch")
    require(toc["verification_status"] == "verified_from_hash_locked_offline_artifact", "TOC verification mismatch")
    require(toc["chapter_count"] == 9, "TOC must contain nine chapters")
    require(toc["lesson_count"] == 34, "TOC must contain thirty-four lessons")
    require(toc["source_pdf_pages"] == [4, 5, 6], "TOC source PDF pages changed")

    chapters = toc["chapters"]
    require(len(chapters) == 9, "TOC chapter array length mismatch")

    chapter_ids = set()
    lesson_ids = set()
    actual_lessons = 0

    for expected_ordinal, chapter in enumerate(chapters, start=1):
        cid = chapter["id"]
        require(CHAPTER_RE.fullmatch(cid) is not None, f"invalid chapter id: {cid}")
        require(cid not in chapter_ids, f"duplicate chapter id: {cid}")
        require(chapter["ordinal"] == expected_ordinal, f"chapter ordinal mismatch: {cid}")
        require(bool(chapter["title_fa"].strip()), f"empty chapter title: {cid}")
        require(chapter["printed_start_page"] > 0, f"invalid chapter printed page: {cid}")
        require(chapter["printed_review_page"] > chapter["printed_start_page"], f"invalid review page: {cid}")
        chapter_ids.add(cid)

        for expected_lesson_ordinal, lesson in enumerate(chapter["lessons"], start=1):
            lid = lesson["id"]
            require(LESSON_RE.fullmatch(lid) is not None, f"invalid lesson id: {lid}")
            require(lid.startswith(cid + "-LS-"), f"lesson/chapter mismatch: {lid}")
            require(lid not in lesson_ids, f"duplicate lesson id: {lid}")
            require(lesson["ordinal"] == expected_lesson_ordinal, f"lesson ordinal mismatch: {lid}")
            require(bool(lesson["title_fa"].strip()), f"empty lesson title: {lid}")
            require(lesson["printed_start_page"] > 0, f"invalid lesson printed page: {lid}")
            lesson_ids.add(lid)
            actual_lessons += 1

    require(actual_lessons == 34, "actual lesson count mismatch")

    require(contract["milestone_state"] == "source_contract_ready", "M1.0 contract is not ready")
    require(contract["source_gate"]["offline_official_artifact_verified"] is True, "offline source gate not satisfied")
    require(contract["source_gate"]["live_transport_verification_pending"] is True, "live TLS follow-up must remain pending")
    require(contract["source_gate"]["live_verification_required_for_m1_0_merge"] is False, "offline acceptance path disabled")
    require(contract["curriculum"]["source_artifact_sha256"] == EXPECTED_SHA, "contract source hash mismatch")

    slots = contract["chapter_slots"]
    require(len(slots) == 9, "contract must contain nine chapter slots")

    toc_by_id = {chapter["id"]: chapter for chapter in chapters}

    for slot in slots:
        cid = slot["id"]
        require(cid in toc_by_id, f"contract chapter missing from TOC: {cid}")
        require(slot["title_fa"] == toc_by_id[cid]["title_fa"], f"chapter title mismatch: {cid}")
        require(slot["lesson_count"] == len(toc_by_id[cid]["lessons"]), f"lesson count mismatch: {cid}")
        require(
            slot["verification_status"] == "verified_from_hash_locked_offline_artifact",
            f"chapter verification status mismatch: {cid}",
        )

    require(skills["skills"] == [], "M1.0 source-contract milestone must still contain zero authored skills")
    require(misconceptions["misconceptions"] == [], "M1.0 source-contract milestone must still contain zero misconceptions")

    thresholds = contract["completion_thresholds"]
    require(thresholds["accepted_skill_min"] == 80, "accepted skill minimum changed")
    require(thresholds["accepted_skill_max"] == 150, "accepted skill maximum changed")
    require(thresholds["requires_teacher_review"] is True, "teacher review gate changed")
    require(thresholds["requires_verified_lesson_alignment"] is True, "lesson alignment gate changed")
    require(thresholds["requires_hash_locked_source_artifact"] is True, "artifact provenance gate changed")

    print("Curriculum offline-source contract validation: PASS")
    print(f"Source artifact SHA256: {EXPECTED_SHA}")
    print(f"Book code: {EXPECTED_BOOK_CODE}")
    print(f"Publication year: {EXPECTED_PUBLICATION_YEAR}")
    print(f"Chapters: {len(chapters)}")
    print(f"Lessons: {actual_lessons}")
    print("Live portal verification: pending because TLS certificate is expired")
    print("M1.0 merge gate: READY via hash-locked offline official artifact")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Curriculum offline-source contract validation: FAIL - {exc}", file=sys.stderr)
        raise