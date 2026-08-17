# M5.4 — Learner-Scoped Persisted Session Discovery

## Objective

M5.4 removes the requirement for an authenticated teacher caller to know persisted practice session IDs before requesting a Teacher Intelligence snapshot.

It adds a bounded learner-scoped discovery capability over the existing adaptive-practice session store.

## Preflight proof

M5.4 v2 proved:

- persisted learner ownership exists
- session storage exists
- session-scoped readers exist
- no existing strong direct learner-scoped session discovery reader exists

Therefore M5.4 adds an explicit adapter rather than claiming an existing reader.

## Storage contract

The existing PostgreSQL table already contains session_id, learner_pseudonym, and updated_at.

The existing M3.2 migration already contains idx_alt_m3_practice_sessions_learner on alt_m3_practice_sessions(learner_pseudonym). No schema migration is required.

## Repository capability

Both the in-memory and PostgreSQL practice repositories gain:

list_sessions_for_learner(learner_pseudonym, limit=100)

The lookup is bounded to 1–100 sessions.

PostgreSQL ordering is deterministic: updated_at DESC, then session_id ASC.

## Teacher Intelligence endpoint

M5.4 adds:

POST /v1/teacher-intelligence/discovered-persisted-snapshot

Request fields:
- learner_id
- optional session_limit from 1 to 100
- optional generated_at

The existing M5.3 caller-supplied endpoint remains unchanged:

POST /v1/teacher-intelligence/persisted-snapshot

## Authorization and persistence order

1. default-disabled Teacher Intelligence gate
2. server-side HMAC secret validation
3. bearer token validation
4. signed learner allowlist authorization
5. bounded learner-scoped session discovery
6. defense-in-depth validation that every discovered snapshot belongs to the learner
7. M5.2 session ownership re-verification
8. persisted event reads
9. deterministic Teacher Intelligence snapshot construction

An unauthorized learner request performs zero persistence discovery reads.

## Out of scope

M5.4 does not add broad roster/classroom/tenant modeling, production teacher accounts/login, direct PII, unbounded learner history enumeration, schema migration, new database env/secret paths, provider/LLM calls, or Render activation/configuration.

## Safety

Teacher Intelligence remains default-disabled.

Issue #23 remains OPEN and genuine teacher acceptance remains 0/0/0.

Production and high-stakes eligibility remain false.
