# Grade 1 Mathematics — Qualified Human Review Runbook

Status: **C1.5 Phase A engineering readiness**

This runbook prepares genuine qualified-teacher review for `IR-MATH-G1`. It does not constitute teacher review or acceptance evidence.

## Locked scope

- 25 source-aligned skills from `learning-graph.json`
- 50 source-aligned prototype items from `item-bank.json`
- source artifact SHA-256: `8C2323CE542ADCB4E53D79287CCCB16A050A2A63EF2484AC337ADDF076B118D4`
- graph version: `0.1.0`
- item-bank version: `0.1.0`

Before any real review session, generate the review package from the exact current graph and item bank. The package builder computes an inventory digest from every Skill/Item ID and version and then computes a package SHA-256. These values must accompany the eventual submission. A submission against a changed inventory is rejected as stale.

## Human-only evidence

A genuine qualified Grade 1/primary mathematics teacher must personally provide reviewer reference, qualification-evidence reference, every accept/revise/reject decision, required rationales, checklist judgments, suggested revisions where applicable, and explicit human attestation.

AI, scripts, operators, fixtures, synthetic E2E data, and demo records may not produce these fields as acceptance evidence.

## Privacy

Raw identity or qualification documents must remain outside Git. Store only non-sensitive references or hashes in review evidence. No learner data is required. Do not publish review access credentials or public tunnels by default.

## Synthetic E2E

Synthetic data may exercise package generation, validation, stale-inventory rejection, missing-qualification rejection, missing-attestation rejection, partial-review rejection, record-version rejection, and acceptance-plan generation. Synthetic markers are explicitly rejected by the acceptance-evidence validator and synthetic runs must keep real accepted counts unchanged.

## Acceptance bridge boundary

A validated human submission can produce a non-mutating acceptance plan. That plan does not modify curriculum state. Applying accepted records requires a separate, visible GitHub lifecycle with explicit evidence. C1.6 product activation remains out of scope.

## Phase B completion

Issue #97 must remain open after this tooling merges. It can close only after a genuine qualified teacher reviews the locked inventory and the resulting human evidence is validated and applied through the acceptance lifecycle.
