# M2.1 — Persisted Diagnostic Sessions + Calibration Evaluation

## Objective

Extend the released M2.0 Diagnostic Engine with durable local-development
diagnostic sessions and an auditable calibration-evaluation baseline.

M2.1 keeps the roadmap direction intact:

Diagnostic selection → evidence → mastery belief → confidence/calibration.

## Scope

M2.1 adds:

- SQLite-backed persisted diagnostic sessions for local development;
- optimistic session versioning to prevent stale concurrent updates;
- server-enforced current-item answering;
- append-only diagnostic answer events;
- persisted prior and updated mastery evidence;
- predicted-correctness probability on each answer event;
- Brier score, log loss and expected calibration error (ECE);
- session-level calibration reporting;
- restart/re-router persistence tests.

## Storage boundary

SQLite is a local-development adapter for this milestone. It is not declared as
the production system of record.

A later production persistence milestone must use the project's production data
architecture and migration discipline.

## Calibration boundary

M2.1 calibration metrics are engineering evaluation signals, not validated
psychometric claims.

The API explicitly reports:

- development_only=true
- validated_for_high_stakes_use=false

No school placement, grading, promotion, or other high-stakes decision may rely
on this calibration baseline.

## Human-review boundary

M1.7 genuine qualified teacher review remains open.

Until curriculum acceptance is completed:

- accepted skills remain 0;
- accepted diagnostics remain 0;
- diagnostic runtime is development-only;
- synthetic learner sessions may be used for engineering tests;
- no Human Attestation may be fabricated.

## API additions

- POST /v2/diagnostic/sessions
- GET /v2/diagnostic/sessions/{session_id}
- POST /v2/diagnostic/sessions/{session_id}/answer
- GET /v2/diagnostic/sessions/{session_id}/events
- GET /v2/diagnostic/sessions/{session_id}/calibration

The existing M2.0 public item model still excludes the answer key.

## Concurrency

Every persisted session has a monotonically increasing integer version.

Answer writes require expected_version. A stale version is rejected with HTTP
409 rather than silently overwriting newer evidence.

## Next

M2.2 should add cohort-level offline calibration evaluation, deterministic
replay fixtures, and a production persistence contract before pilot use.
