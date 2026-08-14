# M1.2.1 Runtime Vertical Slice Evidence - 2026-08-14

## Base

- Repository: `AmirMotefaker/AI-Learning-Twin`
- Required base release: `v0.2.2-m1.2`
- Required base SHA: `ca07a5c28393df22e4a726ea523c2b7d2781fe43`
- Released curriculum at base: 54 source-aligned skills, 0 accepted skills
- Teacher review: pending

## Pre-change runtime evidence

The local full-stack smoke test successfully started both applications and
returned HTTP 200 for:

- Next.js homepage on port 3000
- FastAPI OpenAPI on port 8000
- FastAPI Swagger UI on port 8000
- `GET /healthz`

Manual mastery probes then exposed two concrete runtime gaps:

1. `THIS-SKILL-DOES-NOT-EXIST` was accepted by
   `POST /v1/mastery/estimate` and returned a normal mastery response.
2. the same student and real skill returned `0.62` on the first correct request
   from prior `0.5`, then returned `0.62` again when the next request omitted
   the prior. This proved that the previous student state was not persisted.

These failures are converted into automated regression tests in this milestone.

## M1.2.1 implementation evidence

The runtime now:

- loads the released 54-skill Grade 8 Mathematics graph;
- rejects unknown skill IDs;
- exposes real source-aligned skills and independently authored diagnostics;
- hides answer keys from the public diagnostic GET response;
- persists student-skill state in SQLite;
- persists attempt history;
- evaluates diagnostic submissions server-side;
- surfaces linked misconception records after incorrect answers;
- produces a deterministic prerequisite-aware next-skill recommendation;
- exposes a Persian-first student demo in the Next.js application.

## Automated evidence

Local and CI gates execute:

```text
uv sync --locked
uv run --locked python -c "import ai_learning_twin_learning_engine; from ai_learning_twin_learning_engine.main import app; print(app.title)"
uv build --wheel
uv run --locked pytest -q
uv run --locked python ../../scripts/validate_curriculum_contract.py
pnpm install --frozen-lockfile
pnpm typecheck
pnpm --filter @alt/web build
```

The regression suite includes explicit assertions for:

- exactly 54 runtime-visible source-aligned skills at this release;
- fake skill rejection with HTTP 404;
- persistence from `0.50 -> 0.62 -> 0.74` across repeated correct requests;
- persistence survives FastAPI app recreation against the same SQLite file;
- answer-key omission from the public diagnostic response;
- persisted diagnostic attempt history;
- misconception surfacing after a wrong answer;
- prerequisite-aware next-skill behavior;
- student-state reset.

## Scope boundary

This milestone does not:

- mark any curriculum skill as accepted;
- replace teacher review;
- claim psychometric calibration;
- implement M2 BKT/item calibration;
- use an LLM as curriculum or mastery source of truth;
- commit or serve the official textbook PDF.

## Lifecycle gate

The implementation script must complete the visible GitHub lifecycle:

Issue -> branch/commit -> Pull Request -> CI evidence -> squash merge ->
exact-SHA tag -> GitHub Release -> Issue close.

Target tag:

`v0.2.3-m1.2.1`
