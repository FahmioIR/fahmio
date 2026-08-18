from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

OFFICIAL_AUTHORITY = (
    "Iran Ministry of Education - "
    "Organization for Educational Research and Planning"
)
OFFICIAL_PORTAL = "https://www.chap.sch.ir/"
ALLOWED_SOURCE_HOSTS = {"chap.sch.ir", "www.chap.sch.ir"}
CATALOG_SCHEMA_VERSION = "1.0.0"
SOURCE_RECORD_SCHEMA_VERSION = "1.0.0"


class CurriculumRepositoryError(ValueError):
    """Raised when curriculum repository provenance rules are violated."""


@dataclass(frozen=True)
class PdfIdentity:
    file_name: str
    sha256: str
    byte_length: int


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise CurriculumRepositoryError(message)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def inspect_pdf(path: Path) -> PdfIdentity:
    _require(path.is_file(), f"PDF source does not exist: {path}")

    with path.open("rb") as handle:
        header = handle.read(8)

    _require(header.startswith(b"%PDF-"), "source artifact is not a PDF file")

    size = path.stat().st_size
    _require(size >= 8, "PDF source is unexpectedly small")

    return PdfIdentity(
        file_name=path.name,
        sha256=sha256_file(path),
        byte_length=size,
    )


def validate_official_source_url(url: str) -> str:
    parsed = urlparse(url)

    _require(parsed.scheme == "https", "official source URL must use HTTPS")
    _require(
        (parsed.hostname or "").lower() in ALLOWED_SOURCE_HOSTS,
        "official source URL must be on chap.sch.ir",
    )
    _require(bool(parsed.path and parsed.path != "/"), "source page URL must be specific")

    return url


def create_source_candidate(
    *,
    pdf_path: Path,
    source_page_url: str,
    title_fa: str,
    grade: int,
    subject_id: str,
    book_code: str,
    publication_year: str,
    school_year: str | None = None,
    track_id: str | None = None,
    registered_at: datetime | None = None,
) -> dict[str, Any]:
    _require(1 <= grade <= 12, "grade must be between 1 and 12")
    _require(bool(title_fa.strip()), "title_fa is required")
    _require(bool(book_code.strip()), "book_code is required")
    _require(bool(publication_year.strip()), "publication_year is required")

    normalized_subject = subject_id.strip().lower()
    _require(
        normalized_subject.replace("-", "").isalnum()
        and normalized_subject[0].isalnum(),
        "subject_id must be a lowercase slug",
    )

    normalized_track = track_id.strip().lower() if track_id else None

    source_url = validate_official_source_url(source_page_url)
    identity = inspect_pdf(pdf_path)

    timestamp = registered_at or datetime.now(timezone.utc)
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)

    return {
        "schema_version": SOURCE_RECORD_SCHEMA_VERSION,
        "record_type": "official_textbook_source_candidate",
        "authority": OFFICIAL_AUTHORITY,
        "authority_portal": OFFICIAL_PORTAL,
        "source_page_url": source_url,
        "title_fa": title_fa.strip(),
        "grade": grade,
        "subject_id": normalized_subject,
        "track_id": normalized_track,
        "book_code": book_code.strip(),
        "publication_year": publication_year.strip(),
        "school_year": school_year.strip() if school_year else None,
        "artifact": {
            "file_name": identity.file_name,
            "sha256": identity.sha256,
            "byte_length": identity.byte_length,
            "retention": "external-only-not-committed",
        },
        "verification": {
            "status": "candidate_hash_locked_artifact",
            "registered_at_utc": timestamp.astimezone(timezone.utc)
            .isoformat()
            .replace("+00:00", "Z"),
        },
        "rights": {
            "pdf_committed": False,
            "full_text_committed": False,
            "policy": "metadata-hash-toc-and-product-authored-graph-only",
        },
    }


def load_catalog(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def validate_catalog(catalog: dict[str, Any], repo_root: Path) -> None:
    _require(
        catalog.get("schema_version") == CATALOG_SCHEMA_VERSION,
        "catalog schema version mismatch",
    )
    _require(catalog.get("country") == "IR", "catalog country must be IR")
    _require(catalog.get("locale") == "fa-IR", "catalog locale must be fa-IR")

    authority = catalog.get("authority") or {}
    _require(
        authority.get("portal") == OFFICIAL_PORTAL,
        "catalog authority portal must be the official chap.sch.ir portal",
    )

    policy = catalog.get("repository_policy") or {}
    _require(
        policy.get("pdf_retention") == "external-only-not-committed",
        "catalog must forbid PDF retention in git",
    )
    _require(
        policy.get("full_text_redistribution") is False,
        "catalog must forbid full-text redistribution",
    )

    grades = catalog.get("grades")
    _require(isinstance(grades, list), "catalog grades must be a list")
    _require(len(grades) == 12, "catalog must contain exactly 12 grade slots")

    numbers = [entry.get("grade") for entry in grades]
    _require(numbers == list(range(1, 13)), "catalog grades must be ordered 1 through 12")

    seen_curricula: set[str] = set()
    active_curricula: list[str] = []

    for grade_entry in grades:
        grade = grade_entry["grade"]
        books = grade_entry.get("books")
        _require(isinstance(books, list), f"grade {grade} books must be a list")

        for book in books:
            curriculum_id = book.get("curriculum_id")
            _require(bool(curriculum_id), f"grade {grade} book missing curriculum_id")
            _require(
                curriculum_id not in seen_curricula,
                f"duplicate curriculum_id: {curriculum_id}",
            )
            seen_curricula.add(curriculum_id)

            if book.get("status") == "active_existing":
                active_curricula.append(curriculum_id)

                for key in (
                    "data_path",
                    "source_record",
                    "toc_record",
                    "graph_contract",
                ):
                    relative = book.get(key)
                    _require(bool(relative), f"{curriculum_id} missing {key}")
                    _require(
                        (repo_root / relative).exists(),
                        f"{curriculum_id} referenced path does not exist: {relative}",
                    )

    _require(
        active_curricula == ["IR-MATH-G8"],
        "foundation catalog must truthfully expose only existing Grade 8 Mathematics",
    )


def write_source_candidate(record: dict[str, Any], output_path: Path) -> None:
    _require(
        output_path.suffix.lower() == ".json",
        "candidate output must be a JSON file",
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(record, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
