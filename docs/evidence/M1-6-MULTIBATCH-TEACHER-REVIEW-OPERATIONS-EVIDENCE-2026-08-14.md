# M1.6 Multi-Batch Teacher Review Operations — Evidence

Base release: `v0.5.0-m1.5`
Base SHA: `312c69579c7e1277b80e18ba42b4f16639f57773`
Target release: `v0.6.0-m1.6`

## Delivered scope

- three online review batches covering Chapters 1–6;
- 20 + 34 + 44 = 98 online-reviewable skills;
- 20 + 34 + 44 = 98 online-reviewable diagnostics;
- batch catalog endpoint;
- generic batch, draft, autosave, and submit endpoints;
- isolated SQLite draft state per reviewer + batch;
- batch-specific immutable review IDs;
- server-side human-attestation and checklist enforcement retained;
- multi-batch Persian portal selector;
- submission export/verification bridge to the existing M1.4 apply workflow;
- canonical record hash verification;
- exact batch-inventory verification;
- raw export kept outside repository by default;
- full-graph M1.4 acceptance gate evaluated before export write;
- regression tests for all three batches and the acceptance bridge.

## Safety assertions

- no teacher identity is fabricated;
- no qualification evidence is fabricated;
- no teacher rationale is fabricated;
- no human attestation is fabricated;
- no LLM/automation substitution for qualified teacher review;
- online submission does not mutate accepted curriculum state;
- M1.6 release preserves accepted skills = 0 and accepted diagnostics = 0;
- Parent M1 remains IN PROGRESS.

## Next operational step

Collect genuine human submissions for the three batches. Apply valid accepted records in prerequisite order through dedicated GitHub acceptance lifecycles until the Parent M1 threshold of at least 80 accepted skills is reached.
