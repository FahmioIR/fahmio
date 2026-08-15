# M3.4 — Adaptive Practice Product Integration

## Goal

Turn the released M3 adaptive-practice policy/evidence contracts into a
usable, Persian-first development vertical slice.

The product flow is:

`diagnostic attempt → mastery evidence → M3 practice evidence → next action`

## Runtime API

M3.4 adds a development-only product orchestration router:

- `POST /v1/adaptive-practice/sessions`
- `GET /v1/adaptive-practice/sessions/{session_id}`
- `POST /v1/adaptive-practice/sessions/{session_id}/evidence`
- `GET /v1/adaptive-practice/sessions/{session_id}/events`

The router reuses:

- M3.0 deterministic next-best-action policy;
- M3.1 practice evidence/session contract;
- M3.1 optimistic concurrency and idempotency semantics.

## Web

A new Persian-first route is available at:

`/practice`

The page:

1. creates only synthetic learner/session identifiers;
2. loads a target skill and the current synthetic student mastery state;
3. calculates prerequisite gaps from the existing student model;
4. starts a development-only M3 practice session;
5. presents the current product-owned diagnostic item;
6. submits the diagnostic attempt;
7. records the resulting mastery/misconception evidence into M3;
8. displays the next M3 learning action.

## Safety

M1.7 genuine qualified-teacher review is still pending.

Therefore M3.4 is deliberately fail-closed:

- `synthetic=false` is rejected by the practice runtime;
- direct learner PII-like identifiers are rejected;
- `production_eligible=false`;
- `high_stakes_eligible=false`;
- no Human Attestation is created;
- no curriculum acceptance is mutated;
- no Neon credential or connection URI is embedded in web/runtime source.

## Persistence boundary

M3.3 proved that the PostgreSQL practice schema and adapter work on the live
Neon target.

M3.4 does **not** silently bind the student-facing runtime to that live
database. Its default repository is the M3.1 in-memory reference repository,
which is appropriate for this development-only product slice.

This keeps credential/deployment activation explicit rather than accidental.

## Known product boundary

The policy may recommend `PREREQUISITE_REMEDIATION`, `HINT`,
`SPACED_REVIEW`, `HARDER_ITEM`, or `PARALLEL_ITEM`.

M3.4 surfaces that recommendation and can open a new session when the
recommended target skill differs. It does not yet implement a multi-item
action-to-item resolver for harder/parallel/hint variants.

## Next

M3.5 — secret-managed PostgreSQL runtime binding plus action-to-item resolver
and automated browser E2E for the adaptive-practice student flow.
