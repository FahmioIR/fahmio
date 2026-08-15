# M2.3 Production Persistence + Telemetry Contract — Evidence

Date: 2026-08-15

## Release base

- base release: v0.7.2-m2.2
- base SHA: 9b81ca7aadb6c82dc0551ce2209740a75b1419e2
- M1.7 Issue #23 remains OPEN
- accepted skills: 0
- accepted diagnostics: 0

## Contract evidence

M2.3 defines:

- a versioned production repository Protocol;
- expected_version optimistic concurrency;
- mandatory idempotency keys;
- append-only evidence;
- atomic event + snapshot write requirement;
- encryption-at-rest/in-transit requirements;
- opaque learner/session pseudonyms;
- recursive direct-PII field rejection;
- deterministic canonical event SHA256;
- high_stakes_eligible=false as a fail-closed model field.

## Non-goals

This milestone does not:

- configure a production database;
- send telemetry to a third party;
- add deployment secrets;
- define synthetic data as human evidence;
- change M1 acceptance;
- close Issue #23;
- claim high-stakes validation.

## Lifecycle target

Target release: v0.7.3-m2.3
