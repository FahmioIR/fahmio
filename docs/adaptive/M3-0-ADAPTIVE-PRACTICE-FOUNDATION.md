# M3.0 — Adaptive Practice Policy Foundation

## Goal

Start the roadmap-defined M3 Adaptive Practice phase with a deterministic,
auditable next-best-action policy built on top of the released M2 diagnostic
and mastery foundation.

## Scope

The M3.0 policy can recommend exactly one of:

- `PREREQUISITE_REMEDIATION`
- `HINT`
- `SPACED_REVIEW`
- `HARDER_ITEM`
- `PARALLEL_ITEM`

Priority is intentionally deterministic:

1. unresolved prerequisite gap;
2. active misconception;
3. repeated incorrect evidence;
4. due spaced review;
5. high-mastery/high-confidence challenge;
6. recent successful practice challenge;
7. otherwise parallel practice.

The spaced-review baseline uses provisional deterministic intervals of
1, 3, 7, 14, and 30 days. This is a baseline policy to calibrate later from
real outcome data; it is not claimed to be an empirically optimal schedule.

## API

`POST /adaptive-practice/next-action`

The response exposes:

- action type;
- target skill;
- auditable reason code;
- policy version;
- recommended next review time;
- explicit development-only eligibility.

No answer key is returned.

## Safety boundary

- M1.7 Issue #23 remains OPEN.
- Accepted skills remain 0.
- Accepted diagnostics remain 0.
- No Human Attestation is fabricated.
- The policy is `production_eligible=false` while curriculum teacher review is pending.
- No reinforcement learning is introduced.
- No direct PII is required by this policy contract.
- No LLM is used for mastery mutation or action selection.

## Release target

`v0.8.0-m3.0`
