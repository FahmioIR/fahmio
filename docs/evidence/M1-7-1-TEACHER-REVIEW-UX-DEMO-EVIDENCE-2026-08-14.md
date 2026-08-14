# M1.7.1 — Teacher Review UX + Chapter 1 Demo Mode Evidence

Date: 2026-08-14

## Base lock

- repository: `AmirMotefaker/AI-Learning-Twin`
- required base release: `v0.6.0-m1.6`
- required base SHA: `c60b06ac28a868834757bd3544b8afa46746f847`
- accepted skills at base: 0
- accepted diagnostics at base: 0

## UX acceptance criteria

- seven checklist criteria expose click/tap expandable help;
- help is not hover-only;
- explanations are short Persian copy intended for Grade 8 mathematics teachers;
- yes/no controls remain visible;
- demo mode is reachable without teacher credentials;
- demo is Chapter 1 only;
- demo contains 20 skill and 20 diagnostic review items;
- demo decisions/rationales/checklists are explicitly synthetic;
- demo progress reaches 40/40;
- demo submission is disabled;
- human attestation is not created in demo;
- real teacher workflow remains available;
- accepted curriculum state remains unchanged.

## Lifecycle boundary

This Phase A implementation must stop after branch commit, PR creation, exact
PR-head CI, and temporary synthetic preview. Merge, exact-SHA tag, and Release
wait for explicit visual acceptance.
