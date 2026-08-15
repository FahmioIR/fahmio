# M3.0 Adaptive Practice Foundation — Evidence

Date: 2026-08-15

## Exact base

- Release: `v0.7.6-m2.5`
- SHA: `dd2b0c9c8f4e6bff85c9185eee7fedb12bf8e612`

## Implemented

- deterministic next-best-action policy;
- prerequisite remediation priority;
- misconception / repeated-error hint path;
- spaced-review due path;
- harder-item progression path;
- parallel-practice fallback;
- deterministic review scheduling baseline;
- FastAPI next-action contract;
- explicit development-only eligibility.

## Required lifecycle gates

The lifecycle script must pass before merge:

- full learning-engine pytest suite;
- curriculum contract validation;
- static M2 foundation marker validation;
- M1.7 Issue #23 remains OPEN;
- accepted skills = 0;
- accepted diagnostics = 0;
- review records = 0;
- exact changed-file allowlist;
- exact PR-head GitHub CI;
- post-merge exact-SHA validation;
- exact-SHA tag and GitHub Release.

## Safety

This milestone does not substitute automation for qualified-teacher review.
It does not apply synthetic review records and does not change the M1
acceptance state.
