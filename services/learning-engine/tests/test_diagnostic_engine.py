from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from ai_learning_twin_learning_engine.diagnostic_engine import (
    ALGORITHM_VERSION,
    bkt_update,
    confidence_from_evidence,
    create_diagnostic_engine_router,
)


REPO_ROOT = Path(__file__).resolve().parents[3]
CURRICULUM_ROOT = REPO_ROOT / "data" / "curriculum" / "ir" / "math" / "g8"


def make_client() -> TestClient:
    app = FastAPI()
    app.include_router(create_diagnostic_engine_router(CURRICULUM_ROOT))
    return TestClient(app)


def load_diagnostics() -> list[dict]:
    rows: list[dict] = []
    for name in (
        "diagnostics-ch01.json",
        "diagnostics-ch02-ch03.json",
        "diagnostics-ch04-ch06.json",
    ):
        doc = json.loads((CURRICULUM_ROOT / name).read_text(encoding="utf-8"))
        rows.extend(doc["diagnostics"])
    return rows


def test_bkt_correct_evidence_increases_mastery() -> None:
    updated = bkt_update(0.5, True)
    assert 0.5 < updated <= 1.0


def test_bkt_incorrect_evidence_decreases_mastery() -> None:
    updated = bkt_update(0.5, False)
    assert 0.0 <= updated < 0.5


def test_confidence_grows_with_evidence_without_claiming_certainty() -> None:
    values = [confidence_from_evidence(count) for count in range(0, 8)]
    assert values[0] == 0.0
    assert values == sorted(values)
    assert values[-1] < 1.0


def test_metadata_exposes_full_98_item_development_inventory() -> None:
    with make_client() as client:
        response = client.get("/v2/diagnostic/metadata")

    assert response.status_code == 200
    payload = response.json()
    assert payload["skill_count"] == 98
    assert payload["diagnostic_count"] == 98
    assert payload["accepted_skill_count"] == 0
    assert payload["accepted_diagnostic_count"] == 0
    assert payload["development_only"] is True
    assert payload["production_eligible"] is False
    assert payload["content_review_status"] == "teacher_review_pending_development_only"
    assert payload["algorithm_version"] == ALGORITHM_VERSION


def test_next_item_is_deterministic_and_never_leaks_answer_key() -> None:
    body = {
        "student_id": "synthetic-m2-student",
        "answered_item_ids": [],
        "mastery": {},
        "target_chapter_ids": ["IR-MATH-G8-CH-01"],
        "max_items": 8,
    }

    with make_client() as client:
        first = client.post("/v2/diagnostic/next", json=body)
        second = client.post("/v2/diagnostic/next", json=body)

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json() == second.json()

    item = first.json()["item"]
    assert item is not None
    assert "correct_option_index" not in item
    assert "misconception_ids" not in item
    assert item["chapter_ids"] == ["IR-MATH-G8-CH-01"]


def test_answer_is_server_graded_and_updates_linked_skill_beliefs() -> None:
    diagnostics = load_diagnostics()
    diagnostic = diagnostics[0]

    body = {
        "student_id": "synthetic-m2-student",
        "item_id": diagnostic["id"],
        "selected_option_index": diagnostic["correct_option_index"],
        "answered_item_ids": [],
        "mastery": {},
        "target_chapter_ids": [],
        "max_items": 5,
    }

    with make_client() as client:
        response = client.post("/v2/diagnostic/answer", json=body)

    assert response.status_code == 200
    payload = response.json()
    assert payload["correct"] is True
    assert payload["item_id"] == diagnostic["id"]
    assert diagnostic["id"] != payload["next"]["item"]["id"]

    for skill_id in diagnostic["skill_ids"]:
        belief = payload["updated_mastery"][skill_id]
        assert belief["probability"] > 0.5
        assert belief["evidence_count"] == 1

    assert "correct_option_index" not in payload["next"]["item"]


def test_max_item_stop_rule_is_explicit() -> None:
    diagnostics = load_diagnostics()

    with make_client() as client:
        response = client.post(
            "/v2/diagnostic/next",
            json={
                "student_id": "synthetic-m2-student",
                "answered_item_ids": [diagnostics[0]["id"]],
                "mastery": {},
                "target_chapter_ids": [],
                "max_items": 1,
            },
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["stopped"] is True
    assert payload["stop_reason"] == "max_items_reached"
    assert payload["item"] is None


def test_unknown_diagnostic_is_rejected() -> None:
    with make_client() as client:
        response = client.post(
            "/v2/diagnostic/answer",
            json={
                "student_id": "synthetic-m2-student",
                "item_id": "IR-MATH-G8-DIAG-DOES-NOT-EXIST",
                "selected_option_index": 0,
                "answered_item_ids": [],
                "mastery": {},
                "target_chapter_ids": [],
                "max_items": 5,
            },
        )

    assert response.status_code == 404
