# M5.3 — Authenticated Persisted Teacher Intelligence Runtime Binding

## Objective

M5.3 connects two already-released boundaries:

- M5.1 authenticated Teacher Intelligence capability tokens
- M5.2 session-owned persisted evidence adapter

It reuses the practice repository already constructed by `create_practice_runtime_binding()`.

## Runtime reuse

`PracticeRuntimeBinding` already exposes:

- persistence backend metadata
- `repository`

`main.py` already constructs that binding for the adaptive-practice runtime.

M5.3 injects that same repository into the Teacher Intelligence API instead of creating a second database configuration path.

No new database environment variable is introduced.

## Endpoint

`POST /v1/teacher-intelligence/persisted-snapshot`

Request:

- `learner_id`
- `session_ids`
- optional `generated_at`

The endpoint uses the existing M5.1 HMAC teacher capability token.

The signed token must include the requested learner ID.

## Persistence authorization sequence

1. Teacher API feature gate must be enabled.
2. Server-side teacher auth secret must be configured.
3. Bearer capability token must be valid.
4. Signed learner allowlist must contain the requested learner.
5. Runtime persistence repository must be configured.
6. M5.2 loads all requested sessions.
7. Every persisted `learner_pseudonym` must equal the requested learner.
8. Only then are persisted events read and aggregated.

This creates two independent scope checks:

- signed teacher-to-learner capability scope
- persisted session-to-learner ownership scope

## Runtime failure behavior

- feature disabled → 404
- teacher auth not configured → 503
- missing/invalid bearer → 401
- learner outside token scope → 403
- runtime repository unavailable → 503
- persisted session missing → 404
- persisted session owner mismatch → 403
- malformed persisted evidence → controlled 500

## Out of scope

M5.3 does not add:

- learner-session enumeration
- direct learner SQL lookup
- schema migration
- a second database secret/config path
- Render activation/configuration
- production teacher account/tenant identity
- provider/LLM calls

## Deployment state

The Teacher Intelligence API remains default-disabled.

M5.3 does not modify Render, so the public deployment is not activated by this milestone.
