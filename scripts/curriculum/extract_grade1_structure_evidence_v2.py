from __future__ import annotations

import argparse
import json
import re
import tempfile
from pathlib import Path
from urllib.parse import urlparse

from extract_grade1_structure_evidence import (
    PERSIAN_DIGITS,
    PERSIAN_LETTER,
    REGISTRY,
    TARGET_CODES,
    clean_label,
    download_exact_source,
    extract_pages,
    is_safe_candidate,
    normalize,
    toc_candidates,
    verify_identity,
)

NUMBER_ONLY = re.compile(r"^[۰-۹٠-٩0-9]{1,3}$")
STRUCTURE_TOKEN = re.compile(r"(درس|فصل|بخش|نگاره|موضوع|جلسه|آموزش|تمرین)")


def compact_lines(page_text: str) -> list[str]:
    return [
        re.sub(r"\s+", " ", raw).strip()
        for raw in page_text.splitlines()
        if re.sub(r"\s+", " ", raw).strip()
    ]


def parse_number(value: str) -> int | None:
    value = value.translate(PERSIAN_DIGITS)
    return int(value) if value.isdigit() else None


def paired_frontmatter_candidates(pages: list[str]) -> tuple[list[dict], dict]:
    """Extract only short structure-like labels with nearby page-number evidence.

    Persian textbook TOCs can be laid out in separate columns, so pdftotext may emit
    the label and printed page number on adjacent lines instead of one dotted row.
    This fallback remains metadata-only and never treats a candidate as accepted.
    """
    scan_limit = min(32, len(pages))
    found: list[dict] = []
    seen: set[tuple[str, int | None, int]] = set()
    number_only_lines = 0
    short_persian_lines = 0
    structure_token_lines = 0
    toc_marker_pages: list[int] = []

    for pdf_page_index, page_text in enumerate(pages[:scan_limit], start=1):
        lines = compact_lines(page_text)
        normalized_page = normalize(page_text)
        if normalize("فهرست") in normalized_page:
            toc_marker_pages.append(pdf_page_index)

        for index, line in enumerate(lines):
            if NUMBER_ONLY.fullmatch(line):
                number_only_lines += 1

            label = clean_label(line)
            if 2 <= len(label) <= 80 and PERSIAN_LETTER.search(label):
                short_persian_lines += 1
            else:
                continue

            has_structure_token = bool(STRUCTURE_TOKEN.search(label))
            if has_structure_token:
                structure_token_lines += 1

            nearby_number: int | None = None
            for offset in (-2, -1, 1, 2):
                neighbor = index + offset
                if 0 <= neighbor < len(lines) and NUMBER_ONLY.fullmatch(lines[neighbor]):
                    nearby_number = parse_number(lines[neighbor])
                    break

            on_toc_neighborhood = any(abs(pdf_page_index - marker) <= 2 for marker in toc_marker_pages)
            if not has_structure_token and nearby_number is None and not on_toc_neighborhood:
                continue
            if not is_safe_candidate(label):
                continue

            key = (normalize(label), nearby_number, pdf_page_index)
            if key in seen:
                continue
            seen.add(key)

            found.append(
                {
                    "label": label,
                    "toc_printed_page": nearby_number,
                    "toc_evidence_pdf_page": pdf_page_index,
                    "candidate_pdf_page_start": None,
                    "candidate_pdf_page_end": None,
                    "match_count": 0,
                    "confidence": "review_required",
                    "evidence_method": (
                        "split_line_page_number"
                        if nearby_number is not None
                        else "frontmatter_structure_token"
                    ),
                }
            )

    diagnostics = {
        "scan_pdf_pages": scan_limit,
        "number_only_line_count": number_only_lines,
        "short_persian_line_count": short_persian_lines,
        "structure_token_line_count": structure_token_lines,
        "toc_marker_pdf_pages": toc_marker_pages,
    }
    return found, diagnostics


def locate_candidates(candidates: list[dict], pages: list[str]) -> list[dict]:
    normalized_pages = [normalize(page) for page in pages]
    located: list[dict] = []
    for item in candidates:
        needle = normalize(item["label"])
        evidence_page = item.get("toc_evidence_pdf_page") or 0
        matches: list[int] = []
        if len(needle) >= 4:
            for index, page in enumerate(normalized_pages, start=1):
                if index <= evidence_page:
                    continue
                if needle in page:
                    matches.append(index)
        located.append(
            {
                **item,
                "candidate_pdf_page_start": matches[0] if matches else None,
                "match_count": len(matches),
                "confidence": "high" if len(matches) == 1 else "review_required",
            }
        )
    return located


def extract_book(book: dict, temp_dir: Path) -> dict:
    code = str(book["book_code"])
    destination = temp_dir / book["file_name"]
    final_url = download_exact_source(book, destination)
    try:
        identity = verify_identity(book, destination)
        pages = extract_pages(destination)
        if len(pages) != identity["actual"]["pdf_page_count"]:
            raise RuntimeError("pdftotext page split mismatch")

        toc = toc_candidates(pages)
        paired, layout_diagnostics = paired_frontmatter_candidates(pages)
        raw_candidates = toc if toc else paired
        candidates = locate_candidates(raw_candidates, pages)

        return {
            "book_code": code,
            "subject_id": book["subject_id"],
            "file_name": book["file_name"],
            "source_host": urlparse(final_url).hostname,
            "identity": identity,
            "evidence_scope": "short_structure_labels_and_page_references_only",
            "extraction_diagnostics": {
                "strategy": "toc_line" if toc else "split_line_frontmatter",
                "nonempty_text_pages": sum(1 for page in pages if page.strip()),
                "pages_with_persian_text": sum(1 for page in pages if PERSIAN_LETTER.search(page)),
                "toc_candidate_count": len(toc),
                "fallback_candidate_count": len(paired) if not toc else 0,
                **layout_diagnostics,
            },
            "candidate_count": len(candidates),
            "candidate_sections": candidates,
            "review_state": "pending_manual_structure_review",
            "automatic_acceptance_allowed": False,
            "official_structure_created": False,
            "textbook_body_stored": False,
            "page_images_stored": False,
        }
    finally:
        destination.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--book-code", default="all", choices=["all", "101", "103", "104"])
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    selected = [
        book
        for book in registry["books"]
        if str(book["book_code"]) in TARGET_CODES
        and (args.book_code == "all" or str(book["book_code"]) == args.book_code)
    ]
    if not selected:
        raise SystemExit("no target books selected")

    results: list[dict] = []
    with tempfile.TemporaryDirectory(prefix="fahmio-grade1-structure-v2-") as temp:
        for book in selected:
            result = extract_book(book, Path(temp))
            results.append(result)
            print(
                f"C{result['book_code']}: candidates={result['candidate_count']} "
                f"strategy={result['extraction_diagnostics']['strategy']}"
            )

    report = {
        "schema_version": "1.2.0",
        "batch_id": registry["batch_id"],
        "artifact_type": "grade1_structure_evidence",
        "source_identity_required": True,
        "automatic_acceptance_allowed": False,
        "textbook_body_stored": False,
        "page_images_stored": False,
        "results": results,
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
