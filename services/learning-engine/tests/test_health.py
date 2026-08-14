from fastapi.testclient import TestClient

from ai_learning_twin_learning_engine.main import app


def test_healthz() -> None:
    with TestClient(app) as client:
        response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_mastery_baseline_is_bounded() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/v1/mastery/estimate",
            json={
                "student_id": "synthetic-student-001",
                "skill_id": "IR-MATH-G8-ALG-001",
                "correct": True,
                "prior_probability": 0.95,
            },
        )

    assert response.status_code == 200
    payload = response.json()
    assert 0.0 <= payload["probability"] <= 1.0
    assert payload["algorithm_version"] == "m0-baseline-0.1"
