# Fahmio Teacher + Student Experience v1

## Product objective
Fahmio must feel like two purpose-built products sharing one learning engine: a calm, motivating learner workspace and a high-signal teacher workspace.

## Student experience
- One obvious next action: continue learning.
- Home state answers: what am I learning, how am I doing, what should I do next?
- Short learning sessions with visible progress and completion feedback.
- Learn -> diagnose -> practice -> guided help remains one coherent journey.
- Friendly Persian-first language; engineering/release terminology must not appear in learner-facing UI.
- Locked/unreviewed curriculum remains explicit and fail-closed without dominating the experience.
- Mobile-first interaction, large tap targets, readable typography and low cognitive load.
- Motivation comes from progress, mastery and achievable goals rather than pressure or unhealthy streak mechanics.

## Teacher experience
- Teacher landing state answers: which students need attention, what changed, and what should I review next?
- Replace engineering/onboarding copy with teacher-oriented language.
- Primary information architecture: overview, classes, students, assignments/learning activity, insights, curriculum review.
- Surface actionable learning evidence rather than raw telemetry.
- Fast drill-down from class -> student -> skill -> evidence -> recommended instructional action.
- Clear distinction between verified curriculum, pending review, and learner-active material.
- Responsive desktop/tablet workspace with usable mobile summaries.

## Shared design system
- Persian-first RTL with no visible English jargon on Persian surfaces.
- Strong hierarchy, generous spacing, restrained card usage, consistent status semantics.
- Navigation changes by role while preserving shared Fahmio identity.
- Accessible focus states, contrast, keyboard navigation and semantic landmarks.
- Empty/loading/error/locked/success states are designed product states, not technical fallbacks.

## Release gates
1. No production changes during implementation.
2. TypeScript, build and browser E2E pass.
3. Student journey QA on mobile + desktop.
4. Teacher journey QA on desktop + tablet/mobile summary.
5. Persian visible-copy gate.
6. Cloudflare Preview visual QA before merge/promotion.
7. Production promotion only after verified preview and hosting quota availability.
