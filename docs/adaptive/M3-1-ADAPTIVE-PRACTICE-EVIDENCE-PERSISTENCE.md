# M3.1 — Adaptive Practice Evidence Loop + Persistence Contract

## Goal

Turn the released M3.0 next-best-action policy into an auditable evidence loop
with explicit session state, append-only evidence, idempotency, optimistic
concurrency, and atomic event+snapshot semantics.

## Architecture decision

M3.1 does **not** write adaptive-practice events into the existing M2
diagnostic persistence tables.

The M2 PostgreSQL adapter validates the M2 diagnostic telemetry schema before
database writes. Reusing those tables for practice events would mix two
different bounded contexts and make later analysis and retention policy harder.

Instead, M3.1 introduces a versioned practice-specific persistence contract.
M3.2 can implement that contract with PostgreSQL tables and a versioned
migration.

## Evidence loop

1. Load the current practice session snapshot.
2. Receive evidence from a practice item.
3. Consume the already-updated mastery probability/confidence from the M2
   mastery/diagnostic layer; M3.1 does not invent a second mastery estimator.
4. Update deterministic streak and misconception state.
5. Run the released M3.0 next-best-action policy.
6. Build a privacy-safe practice evidence event.
7. Atomically append the event and replace the snapshot at `version + 1`.
8. Make the mutation replay-safe with an idempotency key.

## Persistence invariants

- create idempotency key is mandatory;
- evidence idempotency key is mandatory;
- stale `expected_version` must fail;
- event sequence must equal the resulting snapshot version;
- event append and snapshot replacement are one logical atomic mutation;
- evidence is append-only;
- direct PII is prohibited;
- opaque learner/session pseudonyms are required.

## Safety

- M1.7 Issue #23 remains OPEN.
- Accepted skills remain 0.
- Accepted diagnostics remain 0.
- `production_eligible=false`.
- `high_stakes_eligible=false`.
- Synthetic evidence never substitutes for Human Attestation.
- No LLM is the authority for action selection.
- No reinforcement learning is introduced.

## Release target

`v0.8.1-m3.1`

## Next

M3.2 — PostgreSQL practice persistence adapter + versioned migration.
