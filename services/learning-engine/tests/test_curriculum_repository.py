from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

from ai_learning_twin_learning_engine.curriculum_repository import (
    CurriculumRepositoryError,
    create_source_candidate,
    load_catalog,
    validate_catalog,
    write_source_candidate,
)


ROOT = Path(__file__).resolve().parents[3]
CATALOG = ROOT / "data" / "curriculum" / "ir" / "repository" / "catalog.json"


def test_catalog_has_exactly_twelve_truthful_grade_slots() -> None:
    catalog = load_catalog(CATALOG)
    validate_catalog(catalog, ROOT)

    assert [entry["grade"] for entry in catalog["grades"]] == list(range(1, 13))

    imported = [
        book["curriculum_id"]
        for grade in catalog["grades"]
        for book in grade["books"]
        if book["status"] == "active_existing"
    ]
    assert imported == ["IR-MATH-G8"]


def test_pdf_registration_is_hash_locked_and_does_not_store_full_text(
    tmp_path: Path,
) -> None:
    pdf = tmp_path / "official.pdf"
    pdf.write_bytes(b"%PDF-1.4\nsynthetic-test-only\n%%EOF\n")

    record = create_source_candidate(
        pdf_path=pdf,
        source_page_url="https://www.chap.sch.ir/books/13171",
        title_fa="ریاضی",
        grade=8,
        subject_id="math",
        book_code="805",
        publication_year="1404",
        registered_at=datetime(2026, 8, 18, 9, 0, tzinfo=timezone.utc),
    )

    assert record["artifact"]["file_name"] == "official.pdf"
    assert len(record["artifact"]["sha256"]) == 64
    assert record["artifact"]["retention"] == "external-only-not-committed"
    assert record["rights"]["pdf_committed"] is False
    assert record["rights"]["full_text_committed"] is False

    forbidden = {"full_text", "pages", "content", "text"}
    assert forbidden.isdisjoint(record)


def test_registration_rejects_non_pdf(tmp_path: Path) -> None:
    artifact = tmp_path / "not-a-pdf.bin"
    artifact.write_bytes(b"not a pdf")

    with pytest.raises(CurriculumRepositoryError, match="not a PDF"):
        create_source_candidate(
            pdf_path=artifact,
            source_page_url="https://www.chap.sch.ir/books/1",
            title_fa="آزمایشی",
            grade=1,
            subject_id="sample",
            book_code="1",
            publication_year="1405",
        )


def test_registration_rejects_non_official_host(tmp_path: Path) -> None:
    pdf = tmp_path / "official.pdf"
    pdf.write_bytes(b"%PDF-1.4\n%%EOF\n")

    with pytest.raises(CurriculumRepositoryError, match="chap.sch.ir"):
        create_source_candidate(
            pdf_path=pdf,
            source_page_url="https://example.com/book.pdf",
            title_fa="آزمایشی",
            grade=1,
            subject_id="sample",
            book_code="1",
            publication_year="1405",
        )


def test_candidate_writer_outputs_json_only(tmp_path: Path) -> None:
    record = {
        "record_type": "official_textbook_source_candidate",
        "artifact": {"retention": "external-only-not-committed"},
    }

    output = tmp_path / "candidate.json"
    write_source_candidate(record, output)

    assert json.loads(output.read_text(encoding="utf-8")) == record

    with pytest.raises(CurriculumRepositoryError, match="JSON"):
        write_source_candidate(record, tmp_path / "candidate.pdf")
