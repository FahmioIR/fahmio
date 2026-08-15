from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from ai_learning_twin_learning_engine.diagnostic_sessions import (
    SESSION_SCHEMA_VERSION,
    create_diagnostic_session_router,
)


REPO_ROOT = Path(__file__).resolve().parents[3]
CURRICULUM_ROOT = (
    REPO_ROOT
    / "data"
    / "curriculum"
    / "ir"
    / "math"
    / "g8"
)


def make_client(db_path: Path) -> TestClient:
    app = FastAPI()
    app.include_router(
        create_diagnostic_session_router(
            curriculum_root=CURRICULUM_ROOT,
            db_path=db_path,
        )
    )
    return TestClient(app)


def load_diagnostic(diagnostic_id: str) -> dict:
    for name in (
        "diagnostics-ch01.json",
        "diagnostics-ch02-ch03.json",
        "diagnostics-ch04-ch06.json",
    ):
        doc = json.loads(
            (CURRICULUM_ROOT / name).read_text(
                encoding="utf-8"
            )
        )
        for item in doc["diagnostics"]:
            if item["id"] == diagnostic_id:
                return item

    raise AssertionError(
        f"Diagnostic not found: {diagnostic_id}"
    )


def create_session(
    client: TestClient,
    *,
    max_items: int = 3,
) -> dict:
    response = client.post(
        "/v2/diagnostic/sessions",
        json={
            "student_id": "synthetic-m2-1-student",
            "target_chapter_ids": [
                "IR-MATH-G8-CH-01"
            ],
            "max_items": max_items,
            "initial_mastery": {},
        },
    )
    assert response.status_code == 200
    return response.json()


def test_session_persists_across_router_recreation(
    tmp_path: Path,
) -> None:
    db_path = tmp_path / "sessions.sqlite3"

    with make_client(db_path) as first_client:
        created = create_session(first_client)

    assert db_path.is_file()

    with make_client(db_path) as second_client:
        loaded = second_client.get(
            f"/v2/diagnostic/sessions/{created['session_id']}"
        )

    assert loaded.status_code == 200
    payload = loaded.json()
    assert payload["session_id"] == created["session_id"]
    assert payload["version"] == 0
    assert payload["session_schema_version"] == (
        SESSION_SCHEMA_VERSION
    )
    assert payload["development_only"] is True
    assert payload["production_eligible"] is False


def test_session_response_does_not_leak_answer_key(
    tmp_path: Path,
) -> None:
    db_path = tmp_path / "sessions.sqlite3"

    with make_client(db_path) as client:
        created = create_session(client)

    item = created["next"]["item"]
    assert item is not None
    assert "correct_option_index" not in item
    assert "misconception_ids" not in item


def test_answer_is_server_graded_and_event_is_persisted(
    tmp_path: Path,
) -> None:
    db_path = tmp_path / "sessions.sqlite3"

    with make_client(db_path) as client:
        created = create_session(client)
        item = created["next"]["item"]
        assert item is not None

        source = load_diagnostic(item["id"])

        response = client.post(
            (
                "/v2/diagnostic/sessions/"
                f"{created['session_id']}/answer"
            ),
            json={
                "item_id": item["id"],
                "selected_option_index": (
                    source["correct_option_index"]
                ),
                "expected_version": 0,
            },
        )

        assert response.status_code == 200
        updated = response.json()
        assert updated["version"] == 1
        assert item["id"] in updated["answered_item_ids"]

        for skill_id in item["skill_ids"]:
            belief = updated["mastery"][skill_id]
            assert belief["probability"] > 0.5
            assert belief["evidence_count"] == 1

        events = client.get(
            (
                "/v2/diagnostic/sessions/"
                f"{created['session_id']}/events"
            )
        )

    assert events.status_code == 200
    rows = events.json()["events"]
    assert len(rows) == 1
    assert rows[0]["item_id"] == item["id"]
    assert rows[0]["correct"] is True
    assert 0.0 <= (
        rows[0]["predicted_correct_probability"]
    ) <= 1.0


def test_stale_expected_version_is_rejected(
    tmp_path: Path,
) -> None:
    db_path = tmp_path / "sessions.sqlite3"

    with make_client(db_path) as client:
        created = create_session(client)
        item = created["next"]["item"]
        assert item is not None
        source = load_diagnostic(item["id"])

        first = client.post(
            (
                "/v2/diagnostic/sessions/"
                f"{created['session_id']}/answer"
            ),
            json={
                "item_id": item["id"],
                "selected_option_index": (
                    source["correct_option_index"]
                ),
                "expected_version": 0,
            },
        )
        assert first.status_code == 200

        stale = client.post(
            (
                "/v2/diagnostic/sessions/"
                f"{created['session_id']}/answer"
            ),
            json={
                "item_id": item["id"],
                "selected_option_index": 0,
                "expected_version": 0,
            },
        )

    assert stale.status_code == 409


def test_answer_must_match_current_selected_item(
    tmp_path: Path,
) -> None:
    db_path = tmp_path / "sessions.sqlite3"

    with make_client(db_path) as client:
        created = create_session(client)
        current = created["next"]["item"]
        assert current is not None

        wrong_id = (
            "IR-MATH-G8-DIAG-CH01-020"
            if current["id"] != "IR-MATH-G8-DIAG-CH01-020"
            else "IR-MATH-G8-DIAG-CH01-019"
        )

        response = client.post(
            (
                "/v2/diagnostic/sessions/"
                f"{created['session_id']}/answer"
            ),
            json={
                "item_id": wrong_id,
                "selected_option_index": 0,
                "expected_version": 0,
            },
        )

    assert response.status_code == 409


def test_calibration_report_is_derived_from_persisted_events(
    tmp_path: Path,
) -> None:
    db_path = tmp_path / "sessions.sqlite3"

    with make_client(db_path) as client:
        created = create_session(client)
        item = created["next"]["item"]
        assert item is not None
        source = load_diagnostic(item["id"])

        answer = client.post(
            (
                "/v2/diagnostic/sessions/"
                f"{created['session_id']}/answer"
            ),
            json={
                "item_id": item["id"],
                "selected_option_index": (
                    source["correct_option_index"]
                ),
                "expected_version": 0,
            },
        )
        assert answer.status_code == 200

        calibration = client.get(
            (
                "/v2/diagnostic/sessions/"
                f"{created['session_id']}/calibration"
            )
        )

    assert calibration.status_code == 200
    report = calibration.json()["report"]
    assert report["count"] == 1
    assert report["brier_score"] is not None
    assert report["log_loss"] is not None
    assert report["expected_calibration_error"] is not None
    assert report["development_only"] is True
    assert report["validated_for_high_stakes_use"] is False


def test_max_items_completes_persisted_session(
    tmp_path: Path,
) -> None:
    db_path = tmp_path / "sessions.sqlite3"

    with make_client(db_path) as client:
        created = create_session(
            client,
            max_items=1,
        )
        item = created["next"]["item"]
        assert item is not None
        source = load_diagnostic(item["id"])

        response = client.post(
            (
                "/v2/diagnostic/sessions/"
                f"{created['session_id']}/answer"
            ),
            json={
                "item_id": item["id"],
                "selected_option_index": (
                    source["correct_option_index"]
                ),
                "expected_version": 0,
            },
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "completed"
    assert payload["next"]["stopped"] is True
    assert payload["next"]["stop_reason"] == "max_items_reached"
