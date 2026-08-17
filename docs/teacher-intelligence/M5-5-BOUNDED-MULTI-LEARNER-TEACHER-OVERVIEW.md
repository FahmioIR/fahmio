# M5.5 — Bounded Multi-Learner Teacher Overview

## Objective

M5.5 adds a bounded authenticated overview for several learners already present in a teacher capability token.

It does not introduce roster discovery, classroom membership, tenant enumeration, or a new account system.

## Preflight result

M5.5 v3 proved:

- `TeacherCapabilityClaims` contains signed `learner_ids`
- teacher token issuance and verification exist
- single-learner signed-scope enforcement exists
- M5.4 persisted session discovery exists
- no multi-learner route exists
- no real bound exists on `learner_ids`

Decision:

`PASS_READY_FOR_M5_5_EXPLICIT_BATCH_LIMIT_AND_ALLOWLIST_BOUNDARY_DESIGN`

## Explicit bounds

M5.5 defines:

- teacher capability allowlist: maximum 100 learner pseudonyms
- overview request: maximum 10 learner pseudonyms
- per-learner persisted session discovery: maximum 25 sessions

All learner IDs are authorized before the first persistence read.

## Endpoint

`POST /v1/teacher-intelligence/discovered-overview`

The existing M5.3 and M5.4 endpoints remain unchanged.

## Security order

1. feature gate
2. server-side HMAC secret validation
3. bearer verification
4. request learner normalization and duplicate rejection
5. full-batch signed learner allowlist verification
6. repository availability
7. learner-scoped persisted discovery
8. existing ownership re-verification before event reads

## Result behavior

Each authorized learner produces either:

- `ready` with a snapshot, or
- `no_persisted_sessions` with no snapshot

Request order is preserved.

## Out of scope

No roster/classroom discovery, account expansion, tenant model, PII, schema migration, new DB env, provider/LLM calls, or Render mutation.

## Safety

Teacher Intelligence remains default-disabled. Issue #23 remains OPEN. Accepted skills, diagnostics, and review records remain 0/0/0. Production/high-stakes eligibility remains false.
