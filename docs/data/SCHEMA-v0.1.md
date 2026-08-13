# Learning Data Schema v0.1

## Core aggregates

### Skill
Atomic learning capability.

### AssessmentItem
Product-owned question/task connected to one or more skills.

### Evidence
Observed learner interaction that can update belief about mastery.

### Misconception
Structured hypothesis explaining a recurring error pattern.

### MasteryState
Probability/confidence plus presentation state for a student-skill pair.

### LearningAction
Recommended next step with reason/provenance.

## Auditability

Every mastery mutation should eventually record:
- previous state
- new state
- evidence ID
- algorithm/policy version
- timestamp
- confidence
- optional model metadata if generative AI contributed
