# M2.3 — Production Persistence Contract + Privacy-Safe Telemetry Schema

## Objective

Define the production-facing data contract before connecting the M2 diagnostic
engine to a real production system of record or any telemetry destination.

M2.3 deliberately does **not** deploy an external database and does **not**
export telemetry.

## Persistence contract

A production diagnostic repository must support:

- optimistic concurrency with expected_version;
- idempotency keys for create and answer writes;
- append-only answer/evidence events;
- atomic event + session-snapshot updates;
- encryption in transit and at rest;
- a versioned production migration path;
- no direct PII in diagnostic evidence storage.

The M2.1 SQLite adapter remains a local-development adapter and is not promoted
to production system-of-record status by this milestone.

## Telemetry schema

The telemetry event is versioned as:

m2-diagnostic-telemetry-0.1

It uses opaque learner/session pseudonyms and explicitly excludes direct PII.

The schema carries only the diagnostic evidence needed for:

- replay;
- mastery/calibration evaluation;
- correctness analysis;
- algorithm-version comparison.

## Privacy boundary

Direct identity fields such as name, email, phone, address, national ID and
birthdate are prohibited in the diagnostic telemetry payload.

External telemetry export remains disabled until a later milestone defines:

- production storage provider;
- access controls;
- retention/deletion policy;
- deployment secrets;
- data-processing/privacy review;
- pilot operational policy.

## Human-review and high-stakes boundary

M1.7 Issue #23 remains open and accepted curriculum counts remain 0/0.

Diagnostic content remains development-only until genuine qualified teacher
acceptance.

Telemetry events have high_stakes_eligible=false and the model refuses true.

## Next

M2.4 should implement the first production persistence adapter behind this
contract, with migrations, integration tests, deployment configuration and
privacy-safe retention controls.
