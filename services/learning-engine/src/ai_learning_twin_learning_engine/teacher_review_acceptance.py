from __future__ import annotations

import hashlib
import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ai_learning_twin_learning_engine.teacher_review_portal import (
    get_batch_spec_by_id,
    load_review_batch,
)


@dataclass(frozen=True)
class SubmissionEnvelope:
    submission_id: str
    reviewer_id: str
    batch_id: str
    review_id: str
    record: dict[str, Any]
    record_sha256: str
    submitted_at: str


def canonical_record_sha256(record: dict[str, Any]) -> str:
    text = json.dumps(
        record,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(text.encode("utf-8")).hexdigest().upper()


def load_submission(db_path: Path, submission_id: str) -> SubmissionEnvelope:
    db = db_path.expanduser().resolve()
    if not db.is_file():
        raise ValueError(f"Teacher review SQLite database not found: {db}")

    with sqlite3.connect(db) as connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            """
            SELECT submission_id, reviewer_id, batch_id, review_id,
                   record_json, record_sha256, submitted_at
            FROM teacher_review_submissions
            WHERE submission_id = ?
            """,
            (submission_id,),
        ).fetchone()

    if row is None:
        raise ValueError(f"Teacher review submission not found: {submission_id}")

    try:
        record = json.loads(row["record_json"])
    except json.JSONDecodeError as exc:
        raise ValueError("Stored teacher review record JSON is invalid.") from exc

    return SubmissionEnvelope(
        submission_id=row["submission_id"],
        reviewer_id=row["reviewer_id"],
        batch_id=row["batch_id"],
        review_id=row["review_id"],
        record=record,
        record_sha256=row["record_sha256"],
        submitted_at=row["submitted_at"],
    )


def validate_submission_envelope(
    envelope: SubmissionEnvelope,
    curriculum_root: Path,
) -> dict[str, int | str]:
    actual_sha = canonical_record_sha256(envelope.record)
    if actual_sha != envelope.record_sha256.upper():
        raise ValueError(
            "Stored teacher review record hash mismatch: "
            f"stored={envelope.record_sha256} actual={actual_sha}"
        )

    if envelope.record.get("review_id") != envelope.review_id:
        raise ValueError("Submission review_id does not match the stored review record.")

    reviewer = envelope.record.get("reviewer")
    if not isinstance(reviewer, dict) or reviewer.get("reviewer_id") != envelope.reviewer_id:
        raise ValueError("Submission reviewer_id does not match the stored review record.")

    spec = get_batch_spec_by_id(envelope.batch_id)
    _, skills, diagnostics, _ = load_review_batch(curriculum_root, spec.key)

    expected_skill_ids = {item["id"] for item in skills}
    expected_diag_ids = {item["id"] for item in diagnostics}

    actual_skill_ids = {
        item.get("id")
        for item in envelope.record.get("skill_decisions", [])
        if isinstance(item, dict)
    }
    actual_diag_ids = {
        item.get("id")
        for item in envelope.record.get("diagnostic_decisions", [])
        if isinstance(item, dict)
    }

    if actual_skill_ids != expected_skill_ids:
        raise ValueError(
            f"Submission {envelope.submission_id} does not cover the exact skill set "
            f"for {envelope.batch_id}."
        )

    if actual_diag_ids != expected_diag_ids:
        raise ValueError(
            f"Submission {envelope.submission_id} does not cover the exact diagnostic set "
            f"for {envelope.batch_id}."
        )

    accepted_skills = sum(
        1
        for item in envelope.record["skill_decisions"]
        if item.get("decision") == "accept"
    )
    accepted_diagnostics = sum(
        1
        for item in envelope.record["diagnostic_decisions"]
        if item.get("decision") == "accept"
    )

    return {
        "batch_key": spec.key,
        "batch_id": spec.batch_id,
        "skill_decisions": len(expected_skill_ids),
        "diagnostic_decisions": len(expected_diag_ids),
        "accepted_skill_decisions": accepted_skills,
        "accepted_diagnostic_decisions": accepted_diagnostics,
        "record_sha256": actual_sha,
    }


def write_canonical_record(output_path: Path, record: dict[str, Any]) -> Path:
    target = output_path.expanduser().resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_suffix(target.suffix + ".tmp")

    with temp.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(record, handle, ensure_ascii=False, indent=2)
        handle.write("\n")

    temp.replace(target)
    return target
