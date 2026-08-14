# M1.2.1 Runtime Skill Graph + Student State Vertical Slice

## Purpose

M1.2.1 connects the released Grade 8 Mathematics curriculum data to the running
product for the first time. It is intentionally a narrow vertical slice before
the graph expands into Chapters 4-6.

The milestone answers two defects discovered by the local full-stack smoke test:

1. `/v1/mastery/estimate` accepted an arbitrary fake `skill_id`.
2. repeated requests for the same student and skill restarted from the default
   prior instead of continuing from stored student state.

## Runtime contract

The Learning Engine now loads the released `data/curriculum/ir/math/g8` source
graph directly from the repository checkout.

Runtime-visible data remains **source-aligned and awaiting teacher review**.
This milestone does not promote any skill to `accepted`.

Available runtime capabilities:

- `GET /v1/skills`
- `GET /v1/skills/{skill_id}`
- `GET /v1/skills/{skill_id}/diagnostic`
- `POST /v1/mastery/estimate`
- `POST /v1/diagnostics/attempt`
- `GET /v1/students/{student_id}/state`
- `GET /v1/students/{student_id}/attempts`
- `GET /v1/students/{student_id}/next-skill`
- `DELETE /v1/students/{student_id}/state`

Unknown skill and diagnostic IDs are rejected.

## Student state

M1.2.1 uses a local SQLite state store so repeated requests continue from the
student's previously stored mastery probability.

Default database:

`~/.ai-learning-twin/student-state-m1.2.1.sqlite3`

Override for development or tests:

`ALT_STATE_DB`

The state database is runtime data and is never committed to Git.

This is a local vertical-slice persistence mechanism. A production multi-user
deployment can move the same state contract to PostgreSQL in a later milestone.

## Mastery baseline

The update remains deliberately deterministic and auditable:

- correct observation: `+0.12`
- incorrect observation: `-0.16`
- mastered threshold: `>= 0.85`
- at-risk threshold: `< 0.35`
- otherwise: `LEARNING`

The algorithm version is:

`m1.2.1-runtime-baseline-0.2`

Confidence only increases with observation count in this milestone. It is not a
psychometric confidence interval. M2 owns calibrated mastery estimation.

## Next-skill policy

The deterministic runtime policy is:

1. reinforce an observed `AT_RISK` skill first;
2. otherwise choose the earliest unattempted skill whose prerequisites have
   probability `>= 0.60`;
3. otherwise return an observed non-mastered skill;
4. return no next skill only when no eligible non-mastered path remains.

This policy is deliberately simple and testable. It is not the final adaptive
engine.

## Diagnostic boundary

Diagnostic prompts and options are independently authored project data.
The public diagnostic endpoint does **not** expose `correct_option_index`.

The answer key is evaluated only when an attempt is submitted. A wrong answer
can surface the independently authored misconception records linked to that
diagnostic.

## Student Demo UI

The Next.js home page is upgraded from the M0 foundation card grid into a
Persian-first student runtime demo.

The demo supports:

- selecting a demo student ID;
- loading persistent student state;
- receiving the next real source-aligned skill;
- answering its real independently authored diagnostic;
- seeing correctness, mastery probability, status and misconception signal;
- continuing to the next prerequisite-ready skill;
- resetting the local demo student's state.

The browser talks directly to the local Learning Engine. CORS is restricted to
the local Next.js origins used by the development environment.

## Source and copyright boundary

The runtime loads metadata, independently authored skill records, misconception
records and diagnostic items already released by the project.

The official Grade 8 Mathematics PDF remains external and is not copied,
served, committed or included in the runtime.

## Acceptance gates

M1.2.1 may merge only when all of these pass:

- existing curriculum contract validation;
- Python package import;
- Python wheel build;
- full Learning Engine test suite;
- fake skill regression: rejected;
- repeated-attempt persistence regression: preserved;
- public diagnostic answer-key regression: hidden;
- diagnostic attempt/history regression: persisted;
- deterministic next-skill regression;
- web TypeScript check;
- production Next.js build;
- GitHub Actions CI.

## Parent milestone status

M1 remains in progress.

This vertical slice improves runtime truth and product visibility but does not
change the curriculum acceptance count. Teacher review is still required before
skills can be marked accepted, and M1 still requires the planned 80-150
accepted-skill target.
