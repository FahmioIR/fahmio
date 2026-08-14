from pathlib import Path

from fastapi.testclient import TestClient

from ai_learning_twin_learning_engine.main import create_app


REPO_ROOT = Path(__file__).resolve().parents[3]
CURRICULUM_ROOT = REPO_ROOT / "data" / "curriculum" / "ir" / "math" / "g8"


def test_healthz(tmp_path: Path) -> None:
    app = create_app(
        state_db_path=tmp_path / "state.sqlite3",
        curriculum_root=CURRICULUM_ROOT,
    )

    with TestClient(app) as client:
        response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
