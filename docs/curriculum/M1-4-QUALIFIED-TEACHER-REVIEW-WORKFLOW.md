# M1.4 — Qualified Teacher Review Workflow

## Purpose

M1.3 produced 98 source-aligned Grade 8 mathematics skills and 98 independently
authored diagnostics. Source alignment is not teacher acceptance.

M1.4 adds the infrastructure for a qualified human Grade 8 mathematics teacher
to review items and record explicit decisions without allowing an LLM or
automation to impersonate the reviewer.

## Required reviewer contract

Every applied review record must contain:

- a unique review ID;
- `review_origin = human_teacher_review`;
- `human_attestation = true`;
- reviewer ID and reviewer name;
- role exactly `grade_8_mathematics_teacher`;
- verifiable qualification evidence;
- timezone-aware review timestamp;
- rationale and the seven-item review checklist for every decision.

Decisions are `accept`, `revise`, or `reject`.

An `accept` decision requires every checklist item to pass.

## Acceptance safety

The workflow enforces:

- accepted skills must have qualified teacher evidence;
- accepted diagnostics must have qualified teacher evidence;
- accepted skill prerequisites must themselves be accepted;
- an accepted diagnostic may only link to accepted skills;
- review records are retained as immutable evidence files;
- the manifest count must match the actual accepted state;
- no LLM/automation output may substitute for human attestation.

## CLI

Dry run is the default:

`uv run --locked python scripts/apply_teacher_review.py --record <review.json>`

Explicit mutation:

`uv run --locked python scripts/apply_teacher_review.py --record <review.json> --apply`

After `--apply`, the resulting curriculum and review evidence must be committed
through the normal GitHub Issue → branch → PR → CI → merge → exact-SHA tag →
Release lifecycle.

## Parent M1

The graph threshold is already crossed at 98 source-aligned skills.

Parent M1 must not be marked complete until 80–150 skills are actually accepted
with qualified teacher evidence.
