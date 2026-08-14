from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from ai_learning_twin_learning_engine.teacher_review_portal import (
    BATCH_SPECS,
    CHECKLIST_KEYS,
    create_teacher_review_router,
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
PREFIXES = {
    "IR-MATH-G8-CH-01": "NUM",
    "IR-MATH-G8-CH-02": "PRI",
    "IR-MATH-G8-CH-03": "POL",
    "IR-MATH-G8-CH-04": "ALG",
    "IR-MATH-G8-CH-05": "VEC",
    "IR-MATH-G8-CH-06": "TRI",
}


def _write_curriculum(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    skills: list[dict] = []
    diagnostics_by_file: dict[str, list[dict]] = {
        "diagnostics-ch01.json": [],
        "diagnostics-ch02-ch03.json": [],
        "diagnostics-ch04-ch06.json": [],
    }

    previous_skill_id: str | None = None
    global_index = 0

    for chapter_id, count in CHAPTER_COUNTS.items():
        prefix = PREFIXES[chapter_id]
        for number in range(1, count + 1):
            global_index += 1
            skill_id = f"IR-MATH-G8-{prefix}-{number:03d}"
            prerequisites = [] if previous_skill_id is None else [previous_skill_id]
            skills.append(
                {
                    "id": skill_id,
                    "chapter_id": chapter_id,
                    "title_fa": f"مهارت آزمایشی {global_index}",
                    "description_fa": "توضیح آزمایشی",
                    "prerequisite_ids": prerequisites,
                    "mastery_evidence": ["شاهد آزمایشی"],
                    "misconception_ids": [f"IR-MATH-G8-MIS-{global_index:03d}"],
                    "difficulty_band": 1,
                    "source_alignment": {},
                    "review_status": "source-aligned",
                }
            )
            diagnostics_by_file[DIAGNOSTIC_FILES[chapter_id]].append(
                {
                    "id": f"IR-MATH-G8-DIAG-{global_index:03d}",
                    "skill_ids": [skill_id],
                    "prompt_fa": f"سؤال آزمایشی {global_index}",
                    "options_fa": ["گزینه ۱", "گزینه ۲", "گزینه ۳", "گزینه ۴"],
                    "correct_option_index": 1,
                    "misconception_ids": [f"IR-MATH-G8-MIS-{global_index:03d}"],
                    "source_alignment": {},
                    "authorship": "independently_authored",
                    "review_status": "draft",
                }
            )
            previous_skill_id = skill_id

    (root / "skills.json").write_text(
        json.dumps(
            {"accepted_skill_count": 0, "skills": skills},
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    for filename, diagnostics in diagnostics_by_file.items():
        (root / filename).write_text(
            json.dumps({"diagnostics": diagnostics}, ensure_ascii=False),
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
    return {"Authorization": f"Bearer {payload['session_token']}"}, payload


def _complete_draft(payload: dict, decision: str = "revise") -> dict:
    for item in payload["skill_decisions"] + payload["diagnostic_decisions"]:
        item["decision"] = decision
        item["rationale"] = "بررسی انسانی کامل برای آزمون زیرساخت انجام شده است."
        for key in CHECKLIST_KEYS:
            item["checklist"][key] = decision == "accept"
    payload["human_attestation"] = True
    return payload


def test_portal_requires_session(tmp_path: Path) -> None:
    client = _client(tmp_path)
    assert client.get("/v1/teacher-review/batches").status_code == 401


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


def test_catalog_exposes_all_98_reviewable_items(tmp_path: Path) -> None:
    client = _client(tmp_path)
    headers, _ = _session(client)
    response = client.get("/v1/teacher-review/batches", headers=headers)
    assert response.status_code == 200
    batches = response.json()
    assert [item["key"] for item in batches] == list(BATCH_SPECS)
    assert [item["skill_count"] for item in batches] == [20, 34, 44]
    assert sum(item["skill_count"] for item in batches) == 98
    assert sum(item["diagnostic_count"] for item in batches) == 98


def test_each_batch_has_exact_expected_inventory(tmp_path: Path) -> None:
    client = _client(tmp_path)
    headers, _ = _session(client)

    for key, expected in (("ch01", 20), ("ch02-ch03", 34), ("ch04-ch06", 44)):
        response = client.get(f"/v1/teacher-review/batches/{key}", headers=headers)
        assert response.status_code == 200
        payload = response.json()
        assert len(payload["skills"]) == expected
        assert len(payload["diagnostics"]) == expected
        assert payload["accepted_skill_count"] == 0


def test_unknown_batch_is_404(tmp_path: Path) -> None:
    client = _client(tmp_path)
    headers, _ = _session(client)
    assert client.get("/v1/teacher-review/batches/unknown", headers=headers).status_code == 404


def test_drafts_are_isolated_by_batch(tmp_path: Path) -> None:
    client = _client(tmp_path)
    headers, _ = _session(client)

    first = client.get("/v1/teacher-review/drafts/ch01", headers=headers).json()["draft"]
    first["skill_decisions"][0]["decision"] = "revise"
    first["skill_decisions"][0]["rationale"] = "برای تست نیازمند اصلاح است."
    saved = client.put(
        "/v1/teacher-review/drafts/ch01",
        headers=headers,
        json=first,
    )
    assert saved.status_code == 200

    second = client.get("/v1/teacher-review/drafts/ch02-ch03", headers=headers)
    assert second.status_code == 200
    assert second.json()["draft"]["skill_decisions"][0]["decision"] is None


def test_submit_requires_human_attestation(tmp_path: Path) -> None:
    client = _client(tmp_path)
    headers, _ = _session(client)
    draft = client.get("/v1/teacher-review/drafts/ch01", headers=headers).json()["draft"]
    response = client.post("/v1/teacher-review/submit/ch01", headers=headers, json=draft)
    assert response.status_code == 422


def test_submit_each_batch_creates_m14_record_without_curriculum_mutation(tmp_path: Path) -> None:
    client = _client(tmp_path)
    headers, _ = _session(client)

    expected_counts = {"ch01": 20, "ch02-ch03": 34, "ch04-ch06": 44}
    expected_codes = {"ch01": "CH01", "ch02-ch03": "CH02-CH03", "ch04-ch06": "CH04-CH06"}

    for key, expected_count in expected_counts.items():
        draft = client.get(f"/v1/teacher-review/drafts/{key}", headers=headers).json()["draft"]
        draft = _complete_draft(draft, decision="revise")
        response = client.post(
            f"/v1/teacher-review/submit/{key}",
            headers=headers,
            json=draft,
        )
        assert response.status_code == 200
        result = response.json()
        assert result["status"] == "submitted_for_acceptance_lifecycle"
        assert result["review_id"].startswith(f"IR-MATH-G8-REVIEW-{expected_codes[key]}-")

        record = client.get(
            f"/v1/teacher-review/submissions/{result['submission_id']}/record",
            headers=headers,
        )
        assert record.status_code == 200
        payload = record.json()
        assert payload["review_origin"] == "human_teacher_review"
        assert payload["human_attestation"] is True
        assert payload["reviewer"]["reviewer_role"] == "grade_8_mathematics_teacher"
        assert len(payload["skill_decisions"]) == expected_count
        assert len(payload["diagnostic_decisions"]) == expected_count

    curriculum = json.loads(
        (tmp_path / "curriculum" / "skills.json").read_text(encoding="utf-8")
    )
    assert curriculum["accepted_skill_count"] == 0
    assert all(skill["review_status"] == "source-aligned" for skill in curriculum["skills"])


def test_accepted_item_requires_all_checklist_true(tmp_path: Path) -> None:
    client = _client(tmp_path)
    headers, _ = _session(client)
    draft = client.get("/v1/teacher-review/drafts/ch01", headers=headers).json()["draft"]
    draft = _complete_draft(draft, decision="revise")
    draft["skill_decisions"][0]["decision"] = "accept"
    response = client.post("/v1/teacher-review/submit/ch01", headers=headers, json=draft)
    assert response.status_code == 422
