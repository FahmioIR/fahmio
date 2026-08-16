# M5.0 — Deterministic Teacher Intelligence Foundation

## Objective

M5.0 establishes the first Teacher Intelligence domain layer without exposing learner data through a new public API or dashboard.

The foundation converts normalized learner evidence into a deterministic, explainable snapshot for future authenticated teacher experiences.

## Inputs

Each evidence row contains an opaque learner ID, skill ID, observation time, correctness, mastery probability, confidence, misconception IDs, and synthetic marker.

M5.0 does not introduce names, emails, classroom rosters, or other production student identity.

## Outputs

The snapshot contains:

- per-skill evidence count
- latest mastery probability
- accuracy rate
- average confidence
- mastery trend
- misconception IDs
- deterministic priority score
- strongest-skill ranking
- priority-skill ranking
- misconception hotspots
- recommended next learning action
- data-sufficiency status

## Deterministic action policy

The first policy version is:

m5-teacher-intelligence-0.1

The action space follows the adaptive-learning roadmap:

- harder
- parallel
- hint
- prerequisite_remediation
- spaced_review

The policy is rule-based and explainable. It does not call an LLM or external provider.

## Safety boundary

M5.0 remains a development foundation.

- no public teacher endpoint
- no teacher dashboard exposure
- no production identity
- production_eligible=false
- high_stakes_eligible=false
- Issue #23 remains open
- accepted skills/diagnostics/review records remain 0/0/0
- synthetic evidence cannot count as genuine teacher acceptance

## Next milestone

A later M5 milestone may connect this domain snapshot to authenticated teacher-facing API/UI surfaces after privacy, authorization, and persistence contracts are explicitly defined.
