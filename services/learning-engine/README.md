# AI Learning Twin — Learning Engine

Python package for diagnostic, mastery-estimation and adaptive-learning logic.

## Package layout

`src/ai_learning_twin_learning_engine`

The project uses the uv build backend and is installed into the project environment by `uv sync`.

## Local commands

```text
uv lock
uv sync --locked
uv run --locked python -c "import ai_learning_twin_learning_engine"
uv build --wheel
uv run --locked pytest -q
```

This package is marked `Private :: Do Not Upload` to prevent accidental PyPI publication.
