# M2.1 Persisted Diagnostic Sessions + Calibration — Evidence

Date: 2026-08-15

## Release base

- base release: v0.7.0-m2.0
- base SHA: 9b71f173e573704a00c2bf04c433f983cb1cf9c6
- M1.7 genuine qualified teacher Issue #23 remains OPEN
- accepted skills: 0
- accepted diagnostics: 0

## Implementation

M2.1 adds:

- durable local SQLite session state;
- optimistic version conflict protection;
- current-item enforcement;
- append-only answer events;
- prior/updated mastery evidence snapshots;
- predicted-correctness forecasts;
- Brier score;
- log loss;
- expected calibration error;
- persisted-session restart tests.

## Safety

M2.1 does not:

- accept curriculum content;
- fabricate teacher identity or Human Attestation;
- apply synthetic review evidence;
- claim psychometric validation;
- enable high-stakes use;
- close M1.7 Issue #23.

## Lifecycle validation

The milestone script runs:

- full learning-engine pytest suite;
- curriculum contract validator;
- exact seven-file mutation scope guard;
- PR-head GitHub Actions CI;
- post-merge exact-SHA validation;
- exact merge-SHA tag verification;
- GitHub Release verification.

Target release: v0.7.1-m2.1
