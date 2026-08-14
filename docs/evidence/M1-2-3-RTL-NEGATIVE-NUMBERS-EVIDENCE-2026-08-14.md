# M1.2.3 evidence - RTL negative numbers - 2026-08-14

Manual review of the released M1.2.2 Persian UI identified a high-priority
mathematical typography defect: a source value such as `-6` could visually
appear as `۶-` inside an RTL sentence.

That presentation is mathematically incorrect and ambiguous.

The hotfix:

- preserves Persian digits;
- normalizes a numeric hyphen-minus to Unicode minus `−`;
- isolates signed mathematical tokens with `<bdi dir="ltr">`;
- adds a dedicated `.math-inline-number` bidi CSS contract;
- routes diagnostic questions and answers through the mathematical text
  renderer;
- extends the same protection to skill titles and misconception feedback.

Expected visual examples:

- `−۶`
- `−۴`
- `−۱`

The minus sign must appear on the left side of the Persian digit sequence.

Regression boundary:

- released runtime skill count remains 54 source-aligned / 0 accepted;
- learning-engine behavior remains unchanged from M1.2.1;
- M1.2.2 Persian typography/localization remains otherwise unchanged.
