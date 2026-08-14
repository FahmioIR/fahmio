# M1.7.1 — Teacher Review UX + Chapter 1 Demo Mode

## Goal

Make the qualified-teacher review experience understandable without weakening
the human-review contract, and provide a safe full-flow Chapter 1 product demo.

## Checklist UX

Each of the seven review criteria remains a mandatory yes/no judgment in the
real teacher workflow. The UI now adds an explicit expandable help control for
every criterion.

The help text explains:

1. source alignment
2. atomic skill granularity
3. prerequisite logic
4. mastery evidence
5. misconception mapping
6. diagnostic clarity
7. Grade 8 age-appropriate language

The expandable control is click/tap based rather than hover-only so it works on
desktop, tablet, and mobile.

## Chapter 1 demo mode

The login page includes a secondary action:

`مشاهده دموی کامل فصل ۱ — بدون نیاز به ورود`

The demo:

- is Chapter 1 only;
- uses synthetic/non-authoritative content and decisions;
- pre-completes all 20 skill review cards and 20 diagnostic review cards;
- demonstrates accept/revise/reject states;
- demonstrates rationale and checklist states;
- shows a completed progress state;
- disables submission;
- does not create a human attestation;
- does not write a review record;
- does not mutate curriculum acceptance.

## Human-review boundary

The real teacher workflow remains separate. A genuine qualified teacher must
still authenticate with a locally supplied access code, provide qualification
evidence, make every decision, write rationale, complete all seven criteria,
and explicitly attest to the review.

Demo data must never be converted into accepted curriculum evidence.
