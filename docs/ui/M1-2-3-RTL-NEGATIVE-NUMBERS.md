# M1.2.3 - RTL mathematical negative-number hotfix

## Goal

Fix signed-number rendering in Persian RTL educational text.

In mathematics, a negative value must render with the minus sign before the
number, for example `−۶`, not visually reordered as `۶−`.

## Implementation

- tokenize signed mathematical numbers in educational text;
- convert the ASCII hyphen-minus used as a numeric sign to Unicode minus
  `U+2212` for presentation;
- render each signed numeric token in an isolated LTR bidi container;
- preserve Persian digits;
- apply the renderer to diagnostic prompts, answer options, skill titles and
  misconception feedback;
- keep the surrounding sentence RTL.

## CSS contract

`.math-inline-number` uses:

- `direction: ltr`;
- `unicode-bidi: isolate`;
- `display: inline-block`;
- `white-space: nowrap`.

This isolates only the mathematical token. The Persian sentence remains RTL.

## Boundaries

- no curriculum data changes;
- no answer-key changes;
- no mastery algorithm changes;
- no API contract changes;
- teacher review remains pending.
