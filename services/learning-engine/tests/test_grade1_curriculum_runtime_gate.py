from pathlib import Path

from fastapi.testclient import TestClient

from ai_learning_twin_learning_engine.curriculum_runtime_gate import (
    CurriculumRuntimeGate,
)
from ai_learning_twin_learning_engine.main import create_app


REPO_ROOT = Path(__file__).resolve().parents[3]
G8_ROOT = REPO_ROOT / "data" / "curriculum" / "ir" / "math" / "g8"


def test_grade1_source_aligned_is_rejected_even_if_flag_enabled() -> None:
    gate = CurriculumRuntimeGate()

    decision = gate.decide(
        curriculum_id="IR-MATH-G1",
        surface="learn",
        lifecycle_state="source-aligned",
        activation_enabled=True,
    )

    assert decision.allowed is False
    assert decision.reason == "forbidden_lifecycle_state"
    assert decision.audit_event["decision"] == "deny"


def test_grade1_teacher_reviewed_is_disabled_by_default() -> None:
    gate = CurriculumRuntimeGate()

    decision = gate.decide(
        curriculum_id="IR-MATH-G1",
        surface="practice",
        lifecycle_state="teacher-reviewed",
        activation_enabled=False,
    )

    assert decision.allowed is False
    assert decision.reason == "feature_flag_disabled"


def test_grade1_accepted_requires_explicit_activation() -> None:
    gate = CurriculumRuntimeGate()

    disabled = gate.decide(
        curriculum_id="IR-MATH-G1",
        surface="tutor",
        lifecycle_state="accepted",
        activation_enabled=False,
    )

    enabled = gate.decide(
        curriculum_id="IR-MATH-G1",
        surface="tutor",
        lifecycle_state="accepted",
        activation_enabled=True,
    )

    assert disabled.allowed is False
    assert disabled.reason == "feature_flag_disabled"

    assert enabled.allowed is True
    assert enabled.reason == "runtime_permitted"


def test_runtime_decision_is_deterministic() -> None:
    gate = CurriculumRuntimeGate()

    first = gate.decide(
        curriculum_id="IR-MATH-G1",
        surface="learn",
        lifecycle_state="draft",
        activation_enabled=False,
    )

    second = gate.decide(
        curriculum_id="IR-MATH-G1",
        surface="learn",
        lifecycle_state="draft",
        activation_enabled=False,
    )

    assert first.allowed == second.allowed
    assert first.reason == second.reason
    assert first.curriculum_id == second.curriculum_id
    assert first.surface == second.surface
    assert first.lifecycle_state == second.lifecycle_state


def test_runtime_api_denies_grade1_by_default(
    tmp_path: Path,
    monkeypatch,
) -> None:
    monkeypatch.setenv("FAHMIO_GRADE1_RUNTIME_ENABLED", "false")

    app = create_app(
        state_db_path=tmp_path / "state.sqlite3",
        curriculum_root=G8_ROOT,
    )

    with TestClient(app) as client:
        response = client.get(
            "/v1/runtime/curriculum/IR-MATH-G1/learn"
        )

    assert response.status_code == 200

    payload = response.json()

    assert payload["allowed"] is False
    assert payload["activation_enabled"] is False
    assert payload["audit_event"]["decision"] == "deny"


def test_unknown_curriculum_is_rejected(tmp_path: Path) -> None:
    app = create_app(
        state_db_path=tmp_path / "state.sqlite3",
        curriculum_root=G8_ROOT,
    )

    with TestClient(app) as client:
        response = client.get(
            "/v1/runtime/curriculum/UNKNOWN-CURRICULUM/learn"
        )

    assert response.status_code == 404
    assert response.json()["detail"] == (
        "Unknown curriculum_id: UNKNOWN-CURRICULUM"
    )