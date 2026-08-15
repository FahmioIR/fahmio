# M2.2 — Cohort Replay + Offline Calibration Benchmark

## Objective

Add a deterministic offline benchmark around the released M2.1 diagnostic
session and calibration foundation.

The benchmark is intended for engineering regression and calibration analysis,
not for psychometric validation or high-stakes learner decisions.

## Scope

M2.2 adds:

- an explicitly synthetic cohort fixture;
- deterministic replay through the real M2 diagnostic selector and BKT update;
- per-scenario canonical event hashes;
- a cohort-level canonical report hash;
- Brier score, log loss and expected calibration error;
- chapter coverage measurement;
- diagnostic coverage measurement;
- a CLI that emits a reproducible JSON report.

## Synthetic-data boundary

The committed fixture has both:

- synthetic_only=true
- must_not_be_used_as_human_evidence=true

Synthetic cohort data must never be used as teacher-review evidence and must
never mutate M1 curriculum acceptance.

## High-stakes boundary

All benchmark reports retain:

- development_only=true
- validated_for_high_stakes_use=false

No claim is made that the current BKT parameters or calibration results are
valid for placement, grading, promotion, or other high-stakes decisions.

## Determinism

The same curriculum SHA, benchmark fixture and algorithm version must generate
the same canonical report SHA256.

This makes regressions visible before more complex adaptive algorithms are
introduced.

## Next

M2.3 should define a production persistence contract and versioned event schema,
then prepare privacy-safe pilot telemetry ingestion without changing the
teacher-review acceptance boundary.
