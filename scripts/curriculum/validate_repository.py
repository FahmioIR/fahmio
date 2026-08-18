from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE_SRC = ROOT / "services" / "learning-engine" / "src"
sys.path.insert(0, str(ENGINE_SRC))

from ai_learning_twin_learning_engine.curriculum_repository import (  # noqa: E402
    CurriculumRepositoryError,
    load_catalog,
    validate_catalog,
)


def main() -> int:
    catalog_path = ROOT / "data" / "curriculum" / "ir" / "repository" / "catalog.json"

    try:
        catalog = load_catalog(catalog_path)
        validate_catalog(catalog, ROOT)
    except (CurriculumRepositoryError, OSError, ValueError) as exc:
        print(f"CURRICULUM REPOSITORY INVALID: {exc}", file=sys.stderr)
        return 1

    print("CURRICULUM REPOSITORY VALID")
    print("Grades: 1-12")
    print("Imported real curriculum: IR-MATH-G8 only")
    print("PDF retention: external-only-not-committed")
    print("Official source portal: https://www.chap.sch.ir/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
