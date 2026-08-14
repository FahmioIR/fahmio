from __future__ import annotations

import argparse
import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[1]
SERVICE_SRC = REPO_ROOT / "services" / "learning-engine" / "src"
if str(SERVICE_SRC) not in sys.path:
    sys.path.insert(0, str(SERVICE_SRC))

from ai_learning_twin_learning_engine.teacher_review_acceptance import (  # noqa: E402
    load_submission,
    validate_submission_envelope,
    write_canonical_record,
)


def _load_apply_module(repo_root: Path) -> ModuleType:
    path = repo_root / "scripts" / "apply_teacher_review.py"
    spec = importlib.util.spec_from_file_location("m14_apply_teacher_review", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load M1.4 apply workflow: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _is_within(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
    except ValueError:
        return False
    return True


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Export and validate an immutable submitted qualified-teacher review "
            "record from the M1.5/M1.6 SQLite portal store."
        )
    )
    parser.add_argument("--submission-id", required=True)
    parser.add_argument(
        "--db",
        type=Path,
        default=Path(
            os.getenv(
                "ALT_TEACHER_REVIEW_DB",
                Path.home() / ".ai-learning-twin" / "teacher-review-m1.5.sqlite3",
            )
        ),
    )
    parser.add_argument("--repo-root", type=Path, default=REPO_ROOT)
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--write",
        action="store_true",
        help="Write the canonical record to --output. Default is dry-run only.",
    )
    args = parser.parse_args()

    repo_root = args.repo_root.expanduser().resolve()
    curriculum_root = repo_root / "data" / "curriculum" / "ir" / "math" / "g8"

    envelope = load_submission(args.db, args.submission_id)
    summary = validate_submission_envelope(envelope, curriculum_root)

    apply_module = _load_apply_module(repo_root)
    apply_module.validate_record(envelope.record)

    # The M1.4 full-graph acceptance gate is intentionally evaluated before any
    # write. It may reject a later batch until earlier prerequisite records have
    # actually been applied.
    _, resulting_counts = apply_module.prepare_changes(repo_root, envelope.record)

    print(f"submission_id={envelope.submission_id}")
    print(f"batch_id={envelope.batch_id}")
    print(f"review_id={envelope.review_id}")
    print(f"reviewer_id={envelope.reviewer_id}")
    print(f"record_sha256={summary['record_sha256']}")
    print(f"skill_decisions={summary['skill_decisions']}")
    print(f"diagnostic_decisions={summary['diagnostic_decisions']}")
    print(f"accepted_skill_decisions={summary['accepted_skill_decisions']}")
    print(f"accepted_diagnostic_decisions={summary['accepted_diagnostic_decisions']}")
    print(f"resulting_accepted_skills={resulting_counts['accepted_skills']}")
    print(f"resulting_accepted_diagnostics={resulting_counts['accepted_diagnostics']}")
    print("m1.4_full_graph_acceptance_gate=PASS")

    if not args.write:
        print("mode=DRY_RUN")
        print("mutations=NONE")
        return 0

    if args.output is None:
        raise ValueError("--output is required with --write")

    output = args.output.expanduser().resolve()
    if _is_within(output, repo_root):
        raise ValueError(
            "Raw portal export must stay outside the repository. "
            "Use the M1.4 apply workflow to create the immutable repository record."
        )

    written = write_canonical_record(output, envelope.record)
    print("mode=WRITE_EXPORT")
    print(f"output={written}")
    print("repository_mutations=NONE")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"teacher review submission export: FAIL - {exc}", file=sys.stderr)
        raise
