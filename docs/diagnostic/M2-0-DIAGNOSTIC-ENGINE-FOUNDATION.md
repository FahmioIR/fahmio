# M2.0 — Diagnostic Engine Foundation

## Objective

Start the roadmap-defined M2 Diagnostic Engine while M1.7 genuine qualified
teacher review remains an external human dependency.

This milestone implements a deterministic, auditable foundation for:

- Bayesian Knowledge Tracing (BKT) baseline mastery updates;
- evidence-count confidence estimates;
- information-value diagnostic item selection;
- server-side answer grading;
- explicit diagnostic stop rules;
- full Grade 8 Mathematics 98-skill / 98-diagnostic development inventory.

## Safety boundary

The current curriculum inventory is source-aligned but still pending genuine
qualified-teacher acceptance.

Therefore M2.0 is intentionally **development-only**:

- accepted skills remain 0;
- accepted diagnostics remain 0;
- no M1 teacher-review record is fabricated;
- no synthetic result is applied to curriculum acceptance;
- API metadata reports production_eligible=false while acceptance is pending.

M2 development may continue with synthetic students and draft diagnostic content,
but school/pilot production eligibility remains blocked by the M1 human-review gate.

## API

- GET /v2/diagnostic/metadata
- POST /v2/mastery/bkt/update
- POST /v2/diagnostic/next
- POST /v2/diagnostic/answer

The public diagnostic item model deliberately excludes correct_option_index and
misconception_ids.

## Algorithm baseline

### Mastery

M2.0 uses a simple BKT update with explicit guess, slip, and learn parameters.
The algorithm is deterministic and versioned as:

m2-bkt-info-gain-0.1

### Confidence

Confidence is a bounded evidence-count function. It is distinct from the mastery
probability and never claims certainty.

### Item selection

Selection prioritizes items attached to uncertain skills, gives a small bonus to
skills with no evidence yet, and includes prerequisite readiness as a bounded
tie-breaking signal.

This is a transparent information-value baseline, not reinforcement learning.

## Follow-up

M2.1 should connect the diagnostic session model to persisted learner state and
define calibration/offline-evaluation datasets before any more complex model is
introduced.
