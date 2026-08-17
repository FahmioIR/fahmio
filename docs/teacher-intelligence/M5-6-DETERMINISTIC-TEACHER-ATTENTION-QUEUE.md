# M5.6 — Deterministic Teacher Attention Queue

M5.6 converts the bounded M5.5 multi-learner overview into an explainable deterministic teacher attention queue.

The queue does not introduce a new pedagogical score. It reuses `SkillIntelligence.priority_score` exactly. M5.6 preflight v4 proved the existing formula and the existing higher-score-first ordering. A learner's queue score is the exact priority score of that learner's highest-priority skill. Skill ties use `skill_id`; cross-learner ties use `learner_id`. Unscored learners remain visible after scored learners.

Endpoint: `POST /v1/teacher-intelligence/attention-queue`.

The endpoint reuses `BoundedMultiLearnerTeacherOverviewRequest` and directly calls the existing M5.5 `bounded_multi_learner_teacher_overview` function. Existing feature gating, HMAC bearer verification, full-batch signed learner authorization, bounded learner/session limits, owner-scoped discovery, and persistence ownership checks remain authoritative.

Each scored queue item surfaces the existing priority skill's exact score, mastery, accuracy, average confidence, trend, recommended action, reason code, data sufficiency, evidence count, and misconception-hotspot count. No LLM explanation is generated.

Teacher Intelligence remains default-disabled. Issue #23 remains OPEN. Accepted skills, diagnostics, and review records remain 0/0/0. Production and high-stakes eligibility remain false. No roster discovery, new score weights, migration, DB env, provider call, or Render mutation is introduced.
