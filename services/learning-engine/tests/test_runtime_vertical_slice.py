from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from ai_learning_twin_learning_engine.main import create_app


REPO_ROOT = Path(__file__).resolve().parents[3]
CURRICULUM_ROOT = REPO_ROOT / "data" / "curriculum" / "ir" / "math" / "g8"


@pytest.fixture
def client(tmp_path: Path):
    app = create_app(
        state_db_path=tmp_path / "state.sqlite3",
        curriculum_root=CURRICULUM_ROOT,
    )

    with TestClient(app) as test_client:
        yield test_client


def test_runtime_exposes_all_source_aligned_skills(client: TestClient) -> None:
    response = client.get("/v1/skills")

    assert response.status_code == 200
    payload = response.json()
    assert payload["count"] == 98
    assert payload["total_source_aligned_skills"] == 98
    assert payload["skills"][0]["id"] == "IR-MATH-G8-NUM-001"
    assert payload["skills"][0]["review_status"] == "source-aligned"


def test_fake_skill_is_rejected(client: TestClient) -> None:
    response = client.post(
        "/v1/mastery/estimate",
        json={
            "student_id": "synthetic-student-invalid-skill",
            "skill_id": "THIS-SKILL-DOES-NOT-EXIST",
            "correct": True,
            "prior_probability": 0.5,
        },
    )

    assert response.status_code == 404
    assert "Unknown skill_id" in response.json()["detail"]


def test_mastery_state_persists_between_requests(client: TestClient) -> None:
    first = client.post(
        "/v1/mastery/estimate",
        json={
            "student_id": "synthetic-student-persistence",
            "skill_id": "IR-MATH-G8-NUM-004",
            "correct": True,
            "prior_probability": 0.5,
        },
    )
    second = client.post(
        "/v1/mastery/estimate",
        json={
            "student_id": "synthetic-student-persistence",
            "skill_id": "IR-MATH-G8-NUM-004",
            "correct": True,
        },
    )

    assert first.status_code == 200
    assert second.status_code == 200

    first_payload = first.json()
    second_payload = second.json()

    assert first_payload["previous_probability"] == pytest.approx(0.5)
    assert first_payload["probability"] == pytest.approx(0.62)
    assert first_payload["attempt_count"] == 1

    assert second_payload["previous_probability"] == pytest.approx(0.62)
    assert second_payload["probability"] == pytest.approx(0.74)
    assert second_payload["attempt_count"] == 2


def test_mastery_state_survives_app_recreation(tmp_path: Path) -> None:
    db_path = tmp_path / "restart-state.sqlite3"

    first_app = create_app(
        state_db_path=db_path,
        curriculum_root=CURRICULUM_ROOT,
    )
    with TestClient(first_app) as first_client:
        first = first_client.post(
            "/v1/mastery/estimate",
            json={
                "student_id": "synthetic-student-restart",
                "skill_id": "IR-MATH-G8-NUM-004",
                "correct": True,
                "prior_probability": 0.5,
            },
        )

    second_app = create_app(
        state_db_path=db_path,
        curriculum_root=CURRICULUM_ROOT,
    )
    with TestClient(second_app) as second_client:
        second = second_client.post(
            "/v1/mastery/estimate",
            json={
                "student_id": "synthetic-student-restart",
                "skill_id": "IR-MATH-G8-NUM-004",
                "correct": True,
            },
        )

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["probability"] == pytest.approx(0.62)
    assert second.json()["previous_probability"] == pytest.approx(0.62)
    assert second.json()["probability"] == pytest.approx(0.74)

def test_public_diagnostic_hides_answer_key(client: TestClient) -> None:
    response = client.get(
        "/v1/skills/IR-MATH-G8-NUM-004/diagnostic"
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["id"] == "IR-MATH-G8-DIAG-CH01-004"
    assert payload["prompt_fa"] == "حاصل 7-(-5) کدام است؟"
    assert "correct_option_index" not in payload


def test_diagnostic_attempt_updates_mastery_and_history(
    client: TestClient,
) -> None:
    attempt = client.post(
        "/v1/diagnostics/attempt",
        json={
            "student_id": "synthetic-student-diagnostic",
            "diagnostic_id": "IR-MATH-G8-DIAG-CH01-004",
            "selected_option_index": 2,
        },
    )

    assert attempt.status_code == 200
    payload = attempt.json()

    assert payload["correct"] is True
    assert payload["correct_option_index"] == 2
    assert payload["mastery"]["skill_id"] == "IR-MATH-G8-NUM-004"
    assert payload["mastery"]["probability"] == pytest.approx(0.62)

    history = client.get(
        "/v1/students/synthetic-student-diagnostic/attempts"
    )
    assert history.status_code == 200
    history_payload = history.json()
    assert history_payload["count"] == 1
    assert history_payload["attempts"][0]["diagnostic_id"] == (
        "IR-MATH-G8-DIAG-CH01-004"
    )
    assert history_payload["attempts"][0]["correct"] is True


def test_wrong_diagnostic_surfaces_misconception_and_reinforces_skill(
    client: TestClient,
) -> None:
    attempt = client.post(
        "/v1/diagnostics/attempt",
        json={
            "student_id": "synthetic-student-misconception",
            "diagnostic_id": "IR-MATH-G8-DIAG-CH01-001",
            "selected_option_index": 0,
        },
    )

    assert attempt.status_code == 200
    payload = attempt.json()

    assert payload["correct"] is False
    assert payload["mastery"]["label"] == "AT_RISK"
    assert payload["misconceptions"][0]["id"] == "IR-MATH-G8-MIS-001"
    assert payload["next_skill"]["id"] == "IR-MATH-G8-NUM-001"


def test_correct_attempt_unlocks_next_ready_skill(client: TestClient) -> None:
    attempt = client.post(
        "/v1/diagnostics/attempt",
        json={
            "student_id": "synthetic-student-next-skill",
            "diagnostic_id": "IR-MATH-G8-DIAG-CH01-001",
            "selected_option_index": 1,
        },
    )

    assert attempt.status_code == 200
    payload = attempt.json()

    assert payload["correct"] is True
    assert payload["mastery"]["probability"] == pytest.approx(0.62)
    assert payload["next_skill"]["id"] == "IR-MATH-G8-NUM-002"


def test_student_state_can_be_reset(client: TestClient) -> None:
    created = client.post(
        "/v1/mastery/estimate",
        json={
            "student_id": "synthetic-student-reset",
            "skill_id": "IR-MATH-G8-NUM-001",
            "correct": True,
        },
    )
    assert created.status_code == 200

    reset = client.delete(
        "/v1/students/synthetic-student-reset/state"
    )
    assert reset.status_code == 200
    assert reset.json() == {
        "student_id": "synthetic-student-reset",
        "status": "reset",
    }

    state = client.get(
        "/v1/students/synthetic-student-reset/state"
    )
    assert state.status_code == 200
    assert state.json()["attempt_count"] == 0
    assert state.json()["mastery_records"] == []
    assert state.json()["next_skill"]["id"] == "IR-MATH-G8-NUM-001"
