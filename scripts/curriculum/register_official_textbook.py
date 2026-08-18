from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE_SRC = ROOT / "services" / "learning-engine" / "src"
sys.path.insert(0, str(ENGINE_SRC))

from ai_learning_twin_learning_engine.curriculum_repository import (  # noqa: E402
    CurriculumRepositoryError,
    create_source_candidate,
    write_source_candidate,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Register an official Iranian textbook PDF as a hash-locked "
            "Fahmio source candidate without copying the PDF into git."
        )
    )
    parser.add_argument("--pdf", required=True, type=Path)
    parser.add_argument("--source-page-url", required=True)
    parser.add_argument("--title-fa", required=True)
    parser.add_argument("--grade", required=True, type=int)
    parser.add_argument("--subject-id", required=True)
    parser.add_argument("--book-code", required=True)
    parser.add_argument("--publication-year", required=True)
    parser.add_argument("--school-year")
    parser.add_argument("--track-id")
    parser.add_argument("--output", required=True, type=Path)
    return parser


def main() -> int:
    args = build_parser().parse_args()

    try:
        record = create_source_candidate(
            pdf_path=args.pdf.resolve(),
            source_page_url=args.source_page_url,
            title_fa=args.title_fa,
            grade=args.grade,
            subject_id=args.subject_id,
            book_code=args.book_code,
            publication_year=args.publication_year,
            school_year=args.school_year,
            track_id=args.track_id,
        )
        write_source_candidate(record, args.output.resolve())
    except CurriculumRepositoryError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    print(f"Candidate record written: {args.output.resolve()}")
    print(f"SHA256: {record['artifact']['sha256']}")
    print(f"PDF retention: {record['artifact']['retention']}")
    print("PDF bytes copied into repository: NO")
    print("Full textbook text committed: NO")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
