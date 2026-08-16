# M5.1 — Authenticated Teacher Intelligence API Boundary

## Objective

M5.1 exposes the deterministic M5.0 Teacher Intelligence engine behind a controlled authentication and learner-scope boundary.

The endpoint is:

POST /v1/teacher-intelligence/snapshot

## Default state

The API is disabled unless:

ALT_TEACHER_INTELLIGENCE_ENABLED=true

Even when enabled, it fails closed unless a server-side secret of at least 32 characters exists in:

ALT_TEACHER_INTELLIGENCE_AUTH_SECRET

M5.1 does not add either setting to Render.

## Capability token

The boundary uses a dedicated HMAC-SHA256 teacher capability token containing:

- token version
- teacher subject
- fixed teacher role
- learner-ID allowlist
- issued-at timestamp
- expiry timestamp

The requested learner must appear in the signed allowlist.

## Data boundary

M5.1 accepts normalized evidence in the request body and computes the M5.0 deterministic Teacher Intelligence snapshot.

It deliberately does not fetch persisted learner records yet.

This prevents M5.1 from pretending that the repository already has a complete production classroom/roster/tenant authorization model.

## Error boundary

- disabled endpoint → 404
- enabled without valid secret → 503
- missing or invalid bearer token → 401
- learner outside signed scope → 403
- evidence belonging to another learner → 422

## Safety

- no provider/LLM call
- no Render config/secret mutation
- no classroom roster model
- no school/tenant model
- no production teacher login
- production eligibility remains false
- high-stakes eligibility remains false
- Issue #23 remains open
- accepted skills/diagnostics/review records remain 0/0/0

## Next milestone

A later milestone can bind this authenticated boundary to persisted learner evidence only after a durable teacher-to-learner authorization model is explicit.
