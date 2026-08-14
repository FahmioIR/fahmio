# M1.6 — Multi-Batch Qualified Teacher Review Operations

M1.6 extends the released M1.5 teacher portal from one Chapter 1 batch to the complete source-aligned Grade 8 scope currently available in the product: Chapters 1 through 6, 98 skills, and 98 diagnostics.

## Online review batches

The portal exposes three ordered human-review batches:

1. `ch01` — Chapter 1, 20 skills + 20 diagnostics.
2. `ch02-ch03` — Chapters 2–3, 34 skills + 34 diagnostics.
3. `ch04-ch06` — Chapters 4–6, 44 skills + 44 diagnostics.

The batches total 98 source-aligned skills and 98 independently authored diagnostics. Each batch has isolated autosave state and its own explicit human attestation and immutable submitted review record.

## Human-review boundary

The portal does not auto-select decisions, auto-check review criteria, generate teacher rationales, or create human attestation. A real qualified Grade 8 mathematics teacher must supply those values.

An online submission still does **not** mutate curriculum acceptance. It is stored in SQLite as an immutable review record candidate and must pass the repository acceptance gate before any `review_status` or accepted count changes.

## Submission export bridge

`scripts/export_teacher_review_submission.py` bridges an immutable portal submission to the existing M1.4 repository acceptance workflow.

Default mode is dry-run. It verifies:

- the SQLite submission exists;
- stored record SHA256 matches canonical JSON;
- reviewer and review IDs match the submission envelope;
- the record covers the exact skill and diagnostic inventory for its declared batch;
- the M1.4 review-record contract is valid;
- the M1.4 full-graph acceptance gate passes against current repository state.

Only explicit `--write --output <path>` writes a canonical export. The output path must be outside the repository. This avoids accidentally committing a raw portal export or qualification reference before the controlled acceptance lifecycle.

## Required acceptance order

Because the M1.4 apply workflow enforces full prerequisite closure, accepted review records should be applied in curriculum order:

1. Chapter 1;
2. Chapters 2–3;
3. Chapters 4–6.

A later record can be a valid human review while still failing repository acceptance until its earlier prerequisites have actually been accepted.

## Operator example

From `services/learning-engine`:

```text
uv run --locked python ../../scripts/export_teacher_review_submission.py --submission-id TRS-... --db <teacher-review.sqlite3>
```

After dry-run passes, export outside the repository:

```text
uv run --locked python ../../scripts/export_teacher_review_submission.py --submission-id TRS-... --db <teacher-review.sqlite3> --output <outside-repo-review.json> --write
```

Then use the existing M1.4 apply workflow first in dry-run mode. Any actual `--apply` and resulting curriculum changes must be committed through a dedicated Issue → branch → PR → checks → merge → exact-SHA tag → Release lifecycle.

## M1 parent state

M1.6 is operations infrastructure. It does not fabricate qualified-teacher decisions and therefore does not increase accepted counts by itself. Parent M1 remains in progress until genuine human review records result in at least 80 accepted skills.
