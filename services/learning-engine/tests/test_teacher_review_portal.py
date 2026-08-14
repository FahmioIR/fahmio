from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from ai_learning_twin_learning_engine.teacher_review_portal import (
    CHECKLIST_KEYS,
    create_teacher_review_router,
)


def _write_curriculum(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)

    skills = []
    diagnostics = []

    for number in range(1, 21):
        skill_id = f"IR-MATH-G8-NUM-{number:03d}"
        prerequisite_ids = (
            []
            if number == 1
            else [f"IR-MATH-G8-NUM-{number - 1:03d}"]
        )

        skills.append(
            {
                "id": skill_id,
                "chapter_id": "IR-MATH-G8-CH-01",
                "title_fa": f"مهارت آزمایشی {number}",
                "description_fa": "توضیح آزمایشی",
                "prerequisite_ids": prerequisite_ids,
                "mastery_evidence": ["شاهد آزمایشی"],
                "misconception_ids": [f"IR-MATH-G8-MIS-{number:03d}"],
                "difficulty_band": 1,
                "source_alignment": {},
                "review_status": "source-aligned",
            }
        )

        diagnostics.append(
            {
                "id": f"IR-MATH-G8-DIAG-CH01-{number:03d}",
                "skill_ids": [skill_id],
                "prompt_fa": f"سؤال آزمایشی {number}",
                "options_fa": ["گزینه ۱", "گزینه ۲", "گزینه ۳", "گزینه ۴"],
                "correct_option_index": 1,
                "misconception_ids": [f"IR-MATH-G8-MIS-{number:03d}"],
                "source_alignment": {},
                "authorship": "independently_authored",
                "review_status": "draft",
            }
        )

    (root / "skills.json").write_text(
        json.dumps(
            {
                "accepted_skill_count": 0,
                "skills": skills,
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    (root / "diagnostics-ch01.json").write_text(
        json.dumps(
            {"diagnostics": diagnostics},
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def _client(tmp_path: Path) -> TestClient:
    curriculum = tmp_path / "curriculum"
    _write_curriculum(curriculum)

    app = FastAPI()
    app.include_router(
        create_teacher_review_router(
            curriculum_root=curriculum,
            db_path=tmp_path / "review.sqlite3",
            access_code="teacher-secret",
        )
    )
    return TestClient(app)


def _session(client: TestClient) -> tuple[dict[str, str], dict]:
    response = client.post(
        "/v1/teacher-review/session",
        json={
            "access_code": "teacher-secret",
            "reviewer_id": "teacher-001",
            "reviewer_name": "معلم آزمایشی",
            "qualification_evidence": {
                "kind": "teaching_credential",
                "reference": "credential-test-001",
            },
        },
    )
    assert response.status_code == 200

    payload = response.json()
    return (
        {"Authorization": f"Bearer {payload['session_token']}"},
        payload,
    )


def _complete_accept_draft(payload: dict) -> dict:
    for item in payload["skill_decisions"] + payload["diagnostic_decisions"]:
        item["decision"] = "accept"
        item["rationale"] = "بررسی انسانی کامل برای آزمون زیرساخت انجام شده است."

        for key in CHECKLIST_KEYS:
            item["checklist"][key] = True

    payload["human_attestation"] = True
    return payload


def test_portal_requires_session(tmp_path: Path) -> None:
    client = _client(tmp_path)

    response = client.get("/v1/teacher-review/batches/ch01")

    assert response.status_code == 401


def test_wrong_access_code_is_rejected(tmp_path: Path) -> None:
    client = _client(tmp_path)

    response = client.post(
        "/v1/teacher-review/session",
        json={
            "access_code": "wrong",
            "reviewer_id": "teacher-001",
            "reviewer_name": "معلم آزمایشی",
            "qualification_evidence": {
                "kind": "teaching_credential",
                "reference": "credential-test-001",
            },
        },
    )

    assert response.status_code == 401


def test_batch_and_autosave_are_available(tmp_path: Path) -> None:
    client = _client(tmp_path)
    headers, _ = _session(client)

    batch = client.get(
        "/v1/teacher-review/batches/ch01",
        headers=headers,
    )
    assert batch.status_code == 200
    assert len(batch.json()["skills"]) == 20
    assert len(batch.json()["diagnostics"]) == 20

    draft = client.get(
        "/v1/teacher-review/drafts/ch01",
        headers=headers,
    )
    assert draft.status_code == 200
    payload = draft.json()["draft"]
    assert len(payload["skill_decisions"]) == 20
    assert len(payload["diagnostic_decisions"]) == 20

    payload["skill_decisions"][0]["decision"] = "revise"
    payload["skill_decisions"][0]["rationale"] = "برای تست نیازمند اصلاح است."

    saved = client.put(
        "/v1/teacher-review/drafts/ch01",
        headers=headers,
        json=payload,
    )
    assert saved.status_code == 200
    assert saved.json()["updated_at"]


def test_submit_requires_human_attestation(tmp_path: Path) -> None:
    client = _client(tmp_path)
    headers, _ = _session(client)

    draft = client.get(
        "/v1/teacher-review/drafts/ch01",
        headers=headers,
    ).json()["draft"]

    response = client.post(
        "/v1/teacher-review/submit/ch01",
        headers=headers,
        json=draft,
    )

    assert response.status_code == 422


def test_submit_creates_record_without_accepting_curriculum(tmp_path: Path) -> None:
    client = _client(tmp_path)
    headers, _ = _session(client)

    draft = client.get(
        "/v1/teacher-review/drafts/ch01",
        headers=headers,
    ).json()["draft"]

    draft = _complete_accept_draft(draft)

    response = client.post(
        "/v1/teacher-review/submit/ch01",
        headers=headers,
        json=draft,
    )

    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "submitted_for_acceptance_lifecycle"

    record = client.get(
        f"/v1/teacher-review/submissions/{result['submission_id']}/record",
        headers=headers,
    )
    assert record.status_code == 200

    payload = record.json()
    assert payload["review_origin"] == "human_teacher_review"
    assert payload["human_attestation"] is True
    assert payload["reviewer"]["reviewer_role"] == "grade_8_mathematics_teacher"
    assert len(payload["skill_decisions"]) == 20
    assert len(payload["diagnostic_decisions"]) == 20

    curriculum = json.loads(
        (tmp_path / "curriculum" / "skills.json").read_text(encoding="utf-8")
    )
    assert curriculum["accepted_skill_count"] == 0
    assert all(
        skill["review_status"] == "source-aligned"
        for skill in curriculum["skills"]
    )
