# Grade 1 Mathematics — Phase B Teacher Review Portal

Parent: #97

## Purpose

Provide a focused, auditable review surface for a genuine qualified Grade 1 teacher to review the canonical `IR-MATH-G1` inventory.

## Canonical inventory

- 25 skills
- 25 diagnostic items
- 25 practice items
- 10 misconception taxonomy entries as review context

The portal must resolve this inventory from the canonical Grade 1 artifacts and must not substitute demo Grade 8 records or synthetic acceptance evidence.

## Human-only evidence

The reviewer must personally provide:

- reviewer identity/reference
- qualification evidence reference
- `accept | revise | reject` decision for every reviewed record
- required pedagogical rationale
- checklist judgments for correctness, age appropriateness, clarity, curriculum alignment, misconception validity, mastery/diagnostic usefulness and accessibility
- proposed correction for `revise`
- explicit human attestation

No AI, fixture, script or operator shortcut may populate these fields as genuine review evidence.

## Safety and privacy

- No raw qualification document or reviewer PII is committed to Git.
- No student data is collected.
- Synthetic/demo records are visually and structurally separated from genuine evidence.
- Submission is fail-closed when identity reference, qualification reference, attestation, inventory/version binding or required decisions are missing.
- Review does not activate learner runtime.
- Acceptance remains behind the existing validated acceptance bridge.

## UX requirements

1. Show a clear `Grade 1 Mathematics / Phase B` identity and inventory summary.
2. Show progress for Skills, Diagnostic items and Practice items separately.
3. Permit save/resume without treating a draft as acceptance evidence.
4. Surface source/provenance references without redistributing textbook PDFs or long copyrighted passages.
5. Make revise/reject gaps explicit before submission.
6. Require final attestation and qualification reference before a genuine submission can be emitted.
7. Export only the structured review payload expected by the validator/acceptance lifecycle.

## Completion boundary

Engineering completion of this portal does **not** complete Issue #97. Phase B remains open until a genuine qualified Grade 1 teacher performs the review and the resulting evidence passes validation.