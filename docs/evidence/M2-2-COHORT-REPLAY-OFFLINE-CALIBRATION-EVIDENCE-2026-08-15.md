# M2.2 Cohort Replay + Offline Calibration Benchmark — Evidence

Date: 2026-08-15

## Release base

- base release: v0.7.1-m2.1
- base SHA: 9222c815bfa44683f5e5aa8f75b29ca96a36b229
- M1.7 Issue #23 remains OPEN
- accepted skills: 0
- accepted diagnostics: 0

## Implementation evidence

M2.2 adds deterministic synthetic cohort replay using the released diagnostic
selection, BKT mastery updates and M2.1 calibration metrics.

The benchmark records:

- scenario count;
- answer-event count;
- chapter coverage;
- diagnostic coverage;
- per-scenario canonical event SHA256;
- cohort canonical report SHA256;
- Brier score;
- log loss;
- expected calibration error.

## Safety

The fixture and generated report are explicitly synthetic.

They:

- are not teacher-review evidence;
- do not create Human Attestation;
- do not mutate accepted skill/diagnostic counts;
- do not close Issue #23;
- do not establish high-stakes validity.

## Lifecycle validation

The milestone script runs:

- full learning-engine pytest suite;
- curriculum contract validator;
- deterministic benchmark twice and compares canonical report hashes;
- exact six-file mutation scope validation;
- PR-head GitHub Actions CI;
- post-merge exact-SHA validation;
- exact-SHA tag and GitHub Release verification.

Target release: v0.7.2-m2.2
