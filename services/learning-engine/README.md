# AI Learning Twin — Learning Engine

Python package for diagnostic, mastery and adaptive-learning logic.

## Package layout

`src/ai_learning_twin_learning_engine`

The project uses the uv build backend and is installed into the project
environment by `uv sync`.

## Local commands

```text
uv lock
uv sync --locked
uv run --locked python -c "import ai_learning_twin_learning_engine"
uv build --wheel
uv run --locked pytest -q
```

## M1.2.1 runtime vertical slice

The service now reads the released Grade 8 Mathematics skill graph and
independently authored diagnostics from:

`data/curriculum/ir/math/g8`

Student mastery and attempt history are persisted locally in SQLite at:

`~/.ai-learning-twin/student-state-m1.2.1.sqlite3`

Set `ALT_STATE_DB` to override the state database path.

When running outside the source checkout, set `ALT_CURRICULUM_G8_DIR` to the
Grade 8 Mathematics curriculum data directory.

The current runtime estimator remains a deterministic baseline. It is not the
M2 calibrated mastery model.

This package is marked `Private :: Do Not Upload` to prevent accidental PyPI
publication.
