from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import tempfile
import urllib.request
from pathlib import Path
from urllib.parse import urlparse, urlunparse

REGISTRY = Path("data/curriculum/ir/repository/batches/grade-1-1405-1406.json")
TARGET_CODES = {"101", "103", "104"}


def https_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.hostname not in {"chap.sch.ir", "www.chap.sch.ir"}:
        raise ValueError(f"unexpected official source host: {parsed.hostname}")
    return urlunparse(parsed._replace(scheme="https"))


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


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def verify_book(book: dict, temp_dir: Path) -> dict:
    code = str(book["book_code"])
    url = https_url(book["official_source_url"])
    destination = temp_dir / book["file_name"]

    request = urllib.request.Request(url, headers={"User-Agent": "Fahmio-Curriculum-Source-Verifier/1.0"})
    with urllib.request.urlopen(request, timeout=90) as response, destination.open("wb") as output:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            output.write(chunk)

    with destination.open("rb") as handle:
        magic = handle.read(5)
    if magic != b"%PDF-":
        raise RuntimeError(f"C{code}: downloaded artifact is not a PDF")

    actual_sha = sha256_file(destination)
    actual_size = destination.stat().st_size
    actual_pages = pdf_page_count(destination)

    expected_sha = str(book["sha256"]).upper()
    expected_size = int(book["byte_length"])
    expected_pages = int(book["pdf_page_count"])

    result = {
        "book_code": code,
        "subject_id": book["subject_id"],
        "file_name": book["file_name"],
        "source_host": urlparse(url).hostname,
        "source_scheme": "https",
        "sha256_match": actual_sha == expected_sha,
        "byte_length_match": actual_size == expected_size,
        "pdf_page_count_match": actual_pages == expected_pages,
        "expected": {
            "sha256": expected_sha,
            "byte_length": expected_size,
            "pdf_page_count": expected_pages,
        },
        "actual": {
            "sha256": actual_sha,
            "byte_length": actual_size,
            "pdf_page_count": actual_pages,
        },
    }
    result["passed"] = all(
        result[key]
        for key in ("sha256_match", "byte_length_match", "pdf_page_count_match")
    )
    return result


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
    with tempfile.TemporaryDirectory(prefix="fahmio-grade1-source-") as temp:
        temp_dir = Path(temp)
        for book in selected:
            results.append(verify_book(book, temp_dir))

    report = {
        "schema_version": "1.0.0",
        "batch_id": registry["batch_id"],
        "verification_scope": "grade1_official_source_identity",
        "textbook_content_stored": False,
        "results": results,
        "passed": all(item["passed"] for item in results),
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for item in results:
        print(
            f"C{item['book_code']}: "
            f"sha={item['sha256_match']} size={item['byte_length_match']} "
            f"pages={item['pdf_page_count_match']}"
        )

    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
