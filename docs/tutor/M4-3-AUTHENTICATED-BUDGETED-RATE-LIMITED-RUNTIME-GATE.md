# M4.3 — Authenticated, Budgeted, Rate-Limited Tutor Runtime Gate

M4.3 introduces a separate controlled endpoint:

POST /v1/socratic-tutor/live-respond

The public deterministic endpoint remains unchanged:

POST /v1/socratic-tutor/respond

## Foundation controls

- HMAC-authenticated user identity
- server-side per-user minute rate limit
- server-side daily token budget
- pre-call token reservation
- post-call actual-token reconciliation
- provider kill switch
- provider timeout wrapper
- in-process circuit breaker
- deterministic provider=none fallback
- provider secret stays server-side
- no public Render activation in this foundation phase

## Runtime environment

- ALT_TUTOR_LIVE_ENABLED
- ALT_TUTOR_AUTH_SECRET
- ALT_TUTOR_RUNTIME_DB
- ALT_TUTOR_REQUESTS_PER_MINUTE
- ALT_TUTOR_DAILY_TOKEN_BUDGET
- ALT_TUTOR_TOKEN_RESERVATION
- ALT_TUTOR_PROVIDER_TIMEOUT_SECONDS
- ALT_TUTOR_CIRCUIT_FAILURE_THRESHOLD
- ALT_TUTOR_CIRCUIT_COOLDOWN_SECONDS
- GROQ_API_KEY

No secret value belongs in Git, browser code, evidence, or logs.

The runtime gate is fail-safe: the live provider is disabled unless explicitly enabled, authentication is required, quota is reserved before a provider call, and provider failures/timeouts fall back to the deterministic tutor.

Issue #23 remains a separate genuine-human-review gate. M4.3 does not make the product production-eligible or high-stakes-eligible.

Custom-domain work remains deferred.
