from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest

from ai_learning_twin_learning_engine.teacher_review_acceptance import (
    canonical_record_sha256,
    load_submission,
    validate_submission_envelope,
    write_canonical_record,
)
from ai_learning_twin_learning_engine.teacher_review_portal import (
    CHECKLIST_KEYS,
    QualificationEvidence,
    ReviewerProfile,
    TeacherReviewStore,
    _make_record,
    load_review_batch,
)

CHAPTER_COUNTS = {
    "IR-MATH-G8-CH-01": 20,
    "IR-MATH-G8-CH-02": 10,
    "IR-MATH-G8-CH-03": 24,
    "IR-MATH-G8-CH-04": 16,
    "IR-MATH-G8-CH-05": 12,
    "IR-MATH-G8-CH-06": 16,
}
DIAGNOSTIC_FILES = {
    "IR-MATH-G8-CH-01": "diagnostics-ch01.json",
    "IR-MATH-G8-CH-02": "diagnostics-ch02-ch03.json",
    "IR-MATH-G8-CH-03": "diagnostics-ch02-ch03.json",
    "IR-MATH-G8-CH-04": "diagnostics-ch04-ch06.json",
    "IR-MATH-G8-CH-05": "diagnostics-ch04-ch06.json",
    "IR-MATH-G8-CH-06": "diagnostics-ch04-ch06.json",
}


def _write_curriculum(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    skills = []
    diagnostics_by_file = {
        "diagnostics-ch01.json": [],
        "diagnostics-ch02-ch03.json": [],
        "diagnostics-ch04-ch06.json": [],
    }
    index = 0
    for chapter_id, count in CHAPTER_COUNTS.items():
        for _ in range(count):
            index += 1
            skill_id = f"IR-MATH-G8-SKILL-{index:03d}"
            skills.append(
                {
                    "id": skill_id,
                    "chapter_id": chapter_id,
                    "prerequisite_ids": [],
                    "review_status": "source-aligned",
                }
            )
            diagnostics_by_file[DIAGNOSTIC_FILES[chapter_id]].append(
                {
                    "id": f"IR-MATH-G8-DIAG-{index:03d}",
                    "skill_ids": [skill_id],
                    "review_status": "draft",
                }
            )

    (root / "skills.json").write_text(
        json.dumps({"accepted_skill_count": 0, "skills": skills}),
        encoding="utf-8",
    )
    for name, items in diagnostics_by_file.items():
        (root / name).write_text(json.dumps({"diagnostics": items}), encoding="utf-8")


def _complete_draft(skill_ids: list[str], diag_ids: list[str]):
    from ai_learning_twin_learning_engine.teacher_review_portal import DraftRequest, ReviewDecision, ReviewChecklist

    checklist = {key: False for key in CHECKLIST_KEYS}
    return DraftRequest(
        skill_decisions=[
            ReviewDecision(
                id=item_id,
                decision="revise",
                rationale="نیازمند اصلاح برای آزمون زیرساخت است.",
                checklist=ReviewChecklist(**checklist),
            )
            for item_id in skill_ids
        ],
        diagnostic_decisions=[
            ReviewDecision(
                id=item_id,
                decision="revise",
                rationale="نیازمند اصلاح برای آزمون زیرساخت است.",
                checklist=ReviewChecklist(**checklist),
            )
            for item_id in diag_ids
        ],
        human_attestation=True,
    )


def _submission(tmp_path: Path, batch_key: str = "ch02-ch03"):
    curriculum = tmp_path / "curriculum"
    _write_curriculum(curriculum)
    spec, skills, diagnostics, _ = load_review_batch(curriculum, batch_key)
    reviewer = ReviewerProfile(
        reviewer_id="teacher-001",
        reviewer_name="معلم آزمایشی",
        reviewer_role="grade_8_mathematics_teacher",
        qualification_evidence=QualificationEvidence(
            kind="teaching_credential",
            reference="credential-test-001",
        ),
    )
    draft = _complete_draft(
        [item["id"] for item in skills],
        [item["id"] for item in diagnostics],
    )
    review_id, record = _make_record(reviewer, draft, spec)
    db_path = tmp_path / "review.sqlite3"
    store = TeacherReviewStore(db_path)
    submission_id, record_sha, _ = store.save_submission(
        reviewer.reviewer_id,
        spec.batch_id,
        review_id,
        record,
    )
    return curriculum, db_path, submission_id, record_sha, record


def test_submission_envelope_verifies_hash_and_exact_batch_inventory(tmp_path: Path) -> None:
    curriculum, db_path, submission_id, record_sha, _ = _submission(tmp_path)
    envelope = load_submission(db_path, submission_id)
    summary = validate_submission_envelope(envelope, curriculum)
    assert summary["batch_id"] == "CH02-CH03-BATCH-02"
    assert summary["skill_decisions"] == 34
    assert summary["diagnostic_decisions"] == 34
    assert summary["record_sha256"] == record_sha


def test_hash_tampering_is_rejected(tmp_path: Path) -> None:
    curriculum, db_path, submission_id, _, _ = _submission(tmp_path)
    with sqlite3.connect(db_path) as connection:
        connection.execute(
            "UPDATE teacher_review_submissions SET record_sha256 = ? WHERE submission_id = ?",
            ("0" * 64, submission_id),
        )
    envelope = load_submission(db_path, submission_id)
    with pytest.raises(ValueError, match="hash mismatch"):
        validate_submission_envelope(envelope, curriculum)


def test_cross_batch_record_is_rejected(tmp_path: Path) -> None:
    curriculum, db_path, submission_id, _, record = _submission(tmp_path)
    mutated = dict(record)
    mutated["skill_decisions"] = list(mutated["skill_decisions"][:-1])
    serialized = json.dumps(mutated, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    with sqlite3.connect(db_path) as connection:
        connection.execute(
            "UPDATE teacher_review_submissions SET record_json = ?, record_sha256 = ? WHERE submission_id = ?",
            (serialized, canonical_record_sha256(mutated), submission_id),
        )
    envelope = load_submission(db_path, submission_id)
    with pytest.raises(ValueError, match="exact skill set"):
        validate_submission_envelope(envelope, curriculum)


def test_canonical_export_round_trip(tmp_path: Path) -> None:
    curriculum, db_path, submission_id, _, record = _submission(tmp_path, "ch04-ch06")
    envelope = load_submission(db_path, submission_id)
    validate_submission_envelope(envelope, curriculum)
    output = write_canonical_record(tmp_path / "export" / "record.json", envelope.record)
    loaded = json.loads(output.read_text(encoding="utf-8"))
    assert loaded == record
    assert canonical_record_sha256(loaded) == canonical_record_sha256(record)
