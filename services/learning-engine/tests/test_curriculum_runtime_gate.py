from ai_learning_twin_learning_engine.curriculum_runtime_gate import select_curriculum


def test_draft_curriculum_is_rejected():
    result = select_curriculum("IR-MATH-G1", "diagnostic_practice_draft")
    assert result.allowed is False


def test_accepted_curriculum_is_allowed():
    result = select_curriculum("IR-MATH-G1", "accepted")
    assert result.allowed is True
