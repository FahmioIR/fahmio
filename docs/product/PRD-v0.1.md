# PRD v0.1 — Grade 8 Mathematics Learning Twin

## Product objective

Estimate a learner's skill state and select the most useful next learning action.

## Personas

### Student
Grade 8 learner using mobile or desktop web.

### Teacher
Teacher responsible for one or more Grade 8 classes.

### School operator
Later persona; not required for the first closed alpha.

## Core user journeys

### 1. Diagnostic entry
1. Student starts a short adaptive diagnostic.
2. Engine selects the next item based on information value and prerequisites.
3. Responses update mastery estimates.
4. System stops when confidence/coverage criteria are met.
5. Student receives a simple learning map.

### 2. Adaptive practice
1. Engine identifies a target skill.
2. Student attempts an item.
3. Response is classified as correct/incorrect plus evidence metadata.
4. If needed, a misconception hypothesis is updated.
5. Next action can be: harder item, parallel item, hint, prerequisite remediation, spaced review.

### 3. Socratic tutor
The tutor does not immediately reveal an answer when the session policy is learning-oriented.
It uses hints/questions tied to the current skill and misconception hypothesis.

### 4. Teacher intelligence
Teacher sees:
- mastery distribution
- at-risk skills
- misconception clusters
- recommended short interventions
- learner drill-down

## M0/M1 functional model

### Core entities
- Student
- Classroom
- Skill
- SkillPrerequisite
- AssessmentItem
- ItemSkill
- Response
- Evidence
- Misconception
- MasteryState
- LearningAction
- TutorSession

### Mastery state
Initial implementation supports:
- NOT_STARTED
- LEARNING
- AT_RISK
- MASTERED

Internally the engine keeps probability/confidence values; labels are presentation-level abstractions.

## Algorithm track

Start simple and measurable:
1. Rule-based prerequisite graph
2. Bayesian Knowledge Tracing baseline
3. Item difficulty calibration
4. Information-gain diagnostic selection
5. Spaced-review policy
6. Later: IRT / contextual bandits after sufficient data

Do not introduce reinforcement learning before reliable offline evaluation data exists.

## AI policy

LLM is used for:
- explanation variants
- Socratic hints
- misconception classification assistance
- teacher-readable summaries

LLM is not used as the sole authority for:
- official curriculum structure
- mastery state mutation
- assessment answer key
- permissions
- student identity

## Acceptance signals for first pilot

- diagnostic completion rate
- calibration error of mastery estimates
- repeat-test improvement
- teacher agreement with misconception classification
- reduction in unnecessary practice
- no answer leakage in protected learning mode
