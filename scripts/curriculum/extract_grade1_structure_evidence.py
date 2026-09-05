from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import tempfile
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

REGISTRY = Path("data/curriculum/ir/repository/batches/grade-1-1405-1406.json")
TARGET_CODES = {"101", "103", "104"}
ALLOWED_HOSTS = {"chap.sch.ir", "www.chap.sch.ir"}
PERSIAN_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
TOC_LINE = re.compile(r"^(?P<label>.+?)[\s\.·…_\-]{2,}(?P<page>[۰-۹٠-٩0-9]{1,3})\s*$")
HEADING_PREFIX = re.compile(r"^(درس|فصل|بخش|نگاره|موضوع|جلسه|آموزش|تمرین)\b")
PERSIAN_LETTER = re.compile(r"[\u0600-\u06FF]")


def registered_source_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError(f"unexpected official source host: {parsed.hostname}")
    if parsed.scheme not in {"http", "https"}:
        raise ValueError(f"unexpected official source scheme: {parsed.scheme}")
    return url


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def pdf_page_count(path: Path) -> int:
    proc = subprocess.run(
        ["pdfinfo", str(path)],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    for line in proc.stdout.splitlines():
        if line.startswith("Pages:"):
            return int(line.split(":", 1)[1].strip())
    raise RuntimeError("pdfinfo did not report page count")


def download_exact_source(book: dict, destination: Path) -> str:
    url = registered_source_url(book["official_source_url"])
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Fahmio-Curriculum-Structure-Evidence/1.1"},
    )
    with urllib.request.urlopen(request, timeout=90) as response, destination.open("wb") as output:
        final_url = response.geturl()
        final_host = urlparse(final_url).hostname
        if final_host not in ALLOWED_HOSTS:
            raise RuntimeError(f"redirect escaped official host allowlist: {final_host}")
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            output.write(chunk)
    with destination.open("rb") as handle:
        if handle.read(5) != b"%PDF-":
            raise RuntimeError("downloaded artifact is not a PDF")
    return final_url


def verify_identity(book: dict, path: Path) -> dict:
    actual = {
        "sha256": sha256_file(path),
        "byte_length": path.stat().st_size,
        "pdf_page_count": pdf_page_count(path),
    }
    expected = {
        "sha256": str(book["sha256"]).upper(),
        "byte_length": int(book["byte_length"]),
        "pdf_page_count": int(book["pdf_page_count"]),
    }
    checks = {
        "sha256_match": actual["sha256"] == expected["sha256"],
        "byte_length_match": actual["byte_length"] == expected["byte_length"],
        "pdf_page_count_match": actual["pdf_page_count"] == expected["pdf_page_count"],
    }
    if not all(checks.values()):
        raise RuntimeError(f"identity verification failed: {checks}")
    return {"expected": expected, "actual": actual, **checks}


def extract_pages(path: Path) -> list[str]:
    proc = subprocess.run(
        ["pdftotext", "-layout", "-enc", "UTF-8", str(path), "-"],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    pages = proc.stdout.split("\f")
    if pages and not pages[-1].strip():
        pages.pop()
    return pages


def normalize(value: str) -> str:
    value = value.translate(PERSIAN_DIGITS)
    value = value.replace("ي", "ی").replace("ك", "ک")
    return re.sub(r"[^\u0600-\u06FF0-9]+", "", value).lower()


def clean_label(value: str) -> str:
    value = re.sub(r"\s+", " ", value).strip(" .·…_-\t")
    return value[:80]


def is_safe_candidate(label: str) -> bool:
    if len(label) < 2 or len(label) > 80:
        return False
    if not PERSIAN_LETTER.search(label):
        return False
    lowered = label.lower()
    rejected = ("www.", "http", "isbn", "شابک", "وزارت", "چاپ", "تألیف")
    return not any(token in lowered for token in rejected)


def toc_candidates(pages: list[str]) -> list[dict]:
    scan_limit = min(24, len(pages))
    found: list[dict] = []
    seen: set[tuple[str, int]] = set()
    for pdf_page_index, page_text in enumerate(pages[:scan_limit], start=1):
        for raw_line in page_text.splitlines():
            line = re.sub(r"\s+", " ", raw_line).strip()
            if not line or len(line) > 120:
                continue
            match = TOC_LINE.match(line)
            if not match:
                continue
            label = clean_label(match.group("label"))
            if not is_safe_candidate(label):
                continue
            printed_page = int(match.group("page").translate(PERSIAN_DIGITS))
            key = (normalize(label), printed_page)
            if key in seen:
                continue
            seen.add(key)
            found.append(
                {
                    "label": label,
                    "toc_printed_page": printed_page,
                    "toc_evidence_pdf_page": pdf_page_index,
                    "evidence_method": "toc_line",
                }
            )
    return found


def heading_candidates(pages: list[str]) -> list[dict]:
    """Fallback evidence when the PDF has no machine-readable dotted TOC rows.

    This intentionally emits only short heading-like labels and PDF page numbers.
    It does not treat them as official structure and does not persist surrounding
    textbook text.
    """
    found: list[dict] = []
    seen: set[tuple[str, int]] = set()
    for pdf_page_index, page_text in enumerate(pages, start=1):
        for raw_line in page_text.splitlines():
            line = re.sub(r"\s+", " ", raw_line).strip()
            if not line or len(line) > 90:
                continue
            label = clean_label(line)
            if not HEADING_PREFIX.match(label):
                continue
            if not is_safe_candidate(label):
                continue
            key = (normalize(label), pdf_page_index)
            if key in seen:
                continue
            seen.add(key)
            found.append(
                {
                    "label": label,
                    "toc_printed_page": None,
                    "toc_evidence_pdf_page": None,
                    "candidate_pdf_page_start": pdf_page_index,
                    "candidate_pdf_page_end": None,
                    "match_count": 1,
                    "confidence": "review_required",
                    "evidence_method": "heading_prefix_fallback",
                }
            )
    return found


def locate_candidates(candidates: list[dict], pages: list[str]) -> list[dict]:
    normalized_pages = [normalize(page) for page in pages]
    located: list[dict] = []
    for item in candidates:
        needle = normalize(item["label"])
        matches: list[int] = []
        if len(needle) >= 4:
            for index, page in enumerate(normalized_pages, start=1):
                if index <= item["toc_evidence_pdf_page"]:
                    continue
                if needle in page:
                    matches.append(index)
        start = matches[0] if matches else None
        located.append(
            {
                **item,
                "candidate_pdf_page_start": start,
                "match_count": len(matches),
                "confidence": "high" if len(matches) == 1 else "review_required",
            }
        )

    ordered = sorted(
        [item for item in located if item["candidate_pdf_page_start"] is not None],
        key=lambda item: item["candidate_pdf_page_start"],
    )
    for index, item in enumerate(ordered):
        next_start = ordered[index + 1]["candidate_pdf_page_start"] if index + 1 < len(ordered) else None
        item["candidate_pdf_page_end"] = next_start - 1 if next_start else None

    by_key = {(item["label"], item["toc_printed_page"]): item for item in ordered}
    return [by_key.get((item["label"], item["toc_printed_page"]), item) for item in located]


def extract_book(book: dict, temp_dir: Path) -> dict:
    code = str(book["book_code"])
    destination = temp_dir / book["file_name"]
    final_url = download_exact_source(book, destination)
    try:
        identity = verify_identity(book, destination)
        pages = extract_pages(destination)
        if len(pages) != identity["actual"]["pdf_page_count"]:
            raise RuntimeError(
                f"pdftotext page split mismatch: extracted={len(pages)} expected={identity['actual']['pdf_page_count']}"
            )

        toc = toc_candidates(pages)
        if toc:
            candidates = locate_candidates(toc, pages)
            extraction_strategy = "toc_line"
        else:
            candidates = heading_candidates(pages)
            extraction_strategy = "heading_prefix_fallback"

        nonempty_pages = sum(1 for page in pages if page.strip())
        persian_pages = sum(1 for page in pages if PERSIAN_LETTER.search(page))

        return {
            "book_code": code,
            "subject_id": book["subject_id"],
            "file_name": book["file_name"],
            "source_host": urlparse(final_url).hostname,
            "identity": identity,
            "evidence_scope": "short_structure_labels_and_page_references_only",
            "extraction_diagnostics": {
                "strategy": extraction_strategy,
                "nonempty_text_pages": nonempty_pages,
                "pages_with_persian_text": persian_pages,
                "toc_candidate_count": len(toc),
                "fallback_candidate_count": len(candidates) if not toc else 0,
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
    with tempfile.TemporaryDirectory(prefix="fahmio-grade1-structure-") as temp:
        temp_dir = Path(temp)
        for book in selected:
            result = extract_book(book, temp_dir)
            results.append(result)
            diagnostics = result["extraction_diagnostics"]
            print(
                f"C{result['book_code']}: candidates={result['candidate_count']} "
                f"strategy={diagnostics['strategy']} text_pages={diagnostics['nonempty_text_pages']} "
                f"persian_pages={diagnostics['pages_with_persian_text']} review={result['review_state']}"
            )

    report = {
        "schema_version": "1.1.0",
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
