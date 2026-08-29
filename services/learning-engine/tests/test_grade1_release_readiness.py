from pathlib import Path

from fastapi.testclient import TestClient

from ai_learning_twin_learning_engine.curriculum_runtime_gate import (
    CurriculumRuntimeGate,
)
from ai_learning_twin_learning_engine.grade1_release_readiness import (
    BLOCKED_PENDING_HUMAN_REVIEW,
    build_grade1_release_readiness_evidence,
)
from ai_learning_twin_learning_engine.main import create_app


REPO_ROOT = Path(__file__).resolve().parents[3]
G8_ROOT = REPO_ROOT / "data" / "curriculum" / "ir" / "math" / "g8"


def test_grade1_release_readiness_is_blocked_pending_human_review() -> None:
    evidence = build_grade1_release_readiness_evidence(REPO_ROOT)

    assert evidence.curriculum_id == "IR-MATH-G1"
    assert evidence.status == BLOCKED_PENDING_HUMAN_REVIEW
    assert evidence.production_activation_allowed is False


def test_grade1_release_readiness_artifacts_and_provenance_are_valid() -> None:
    evidence = build_grade1_release_readiness_evidence(REPO_ROOT)

    assert evidence.required_artifacts_present is True
    assert evidence.provenance_consistent is True
    assert evidence.lifecycle_gate_safe is True
    assert len(evidence.digest_sha256) == 64


def test_grade1_runtime_smoke_surfaces_fail_closed_by_default() -> None:
    gate = CurriculumRuntimeGate()

    for surface in ("learn", "practice", "tutor"):
        decision = gate.decide(
            curriculum_id="IR-MATH-G1",
            surface=surface,
            lifecycle_state="teacher-reviewed",
            activation_enabled=False,
        )

        assert decision.allowed is False
        assert decision.reason == "feature_flag_disabled"
        assert decision.audit_event["surface"] == surface
        assert decision.audit_event["decision"] == "deny"


def test_grade1_source_aligned_and_draft_states_are_never_activatable() -> None:
    gate = CurriculumRuntimeGate()

    for state in ("source-aligned", "draft", "diagnostic_practice_draft"):
        decision = gate.decide(
            curriculum_id="IR-MATH-G1",
            surface="learn",
            lifecycle_state=state,
            activation_enabled=True,
        )

        assert decision.allowed is False
        assert decision.reason == "forbidden_lifecycle_state"


def test_grade8_runtime_smoke_regression(tmp_path: Path) -> None:
    app = create_app(
        state_db_path=tmp_path / "state.sqlite3",
        curriculum_root=G8_ROOT,
    )

    with TestClient(app) as client:
        response = client.get("/v1/skills?limit=1")

    assert response.status_code == 200
    payload = response.json()
    assert payload["count"] == 1
    assert payload["skills"][0]["id"].startswith("IR-MATH-G8-")