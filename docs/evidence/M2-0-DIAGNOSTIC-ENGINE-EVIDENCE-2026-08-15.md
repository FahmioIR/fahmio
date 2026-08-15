# M2.0 Diagnostic Engine Foundation — Evidence

Date: 2026-08-15

## Release base

- base release: v0.6.2-m1.7.2
- base SHA: b03c593d8b1d538438c6a05bc408fc713309fc1a
- M1.7 genuine human review Issue #23 remains OPEN
- accepted skills before M2.0: 0
- accepted diagnostics before M2.0: 0

## Implementation evidence

M2.0 adds:

- BKT baseline mastery update;
- evidence-count confidence;
- adaptive information-value item selection;
- server-side grading;
- explicit max-items stop rule;
- 98-skill / 98-diagnostic metadata;
- no answer-key leakage through the public item response;
- development-only production gate while teacher acceptance is pending.

## Safety

This milestone does not:

- fabricate a qualified teacher;
- create a human attestation;
- accept any curriculum item;
- close Issue #23;
- apply synthetic data to M1 acceptance;
- introduce reinforcement learning.

## Validation

The milestone lifecycle script runs:

- the full learning-engine pytest suite;
- the curriculum contract validator;
- exact changed-file scope validation;
- PR-head GitHub Actions CI;
- post-merge exact-SHA learning-engine validation.

Final tag target: v0.7.0-m2.0
