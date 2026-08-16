# M5.2 — Session-Owned Persisted Evidence Adapter

## Objective

M5.2 connects the M5.0 Teacher Intelligence domain model to persisted adaptive-practice evidence without inventing a learner-index query that the current persistence layer does not expose.

## Preflight finding

The M5.2 v3 proof established:

- persisted practice sessions carry learner_pseudonym
- persisted practice sessions carry 	arget_skill_id
- repositories expose load_session(session_id)
- repositories expose list_events(session_id)
- persisted practice events carry the evidence fields needed by Teacher Intelligence
- no direct SQL owner predicate such as WHERE learner_pseudonym = ... exists

Therefore the safe reusable contract is **session-owned evidence**, not a claimed direct learner lookup.

## Adapter algorithm

For a requested learner and a set of practice session IDs:

1. normalize and deduplicate session IDs
2. load every persisted session
3. verify every session's learner_pseudonym equals the requested learner
4. fail closed before reading any events if one session is out of scope
5. read events only from verified sessions
6. map each persisted event to TeacherIntelligenceEvidence
7. use the persisted session's 	arget_skill_id as the skill identity
8. aggregate the normalized evidence through the deterministic M5.0 engine

Evidence IDs are namespaced as:

practice:<session_id>:<event_id>

## Security boundary

A caller cannot mix another learner's session into an aggregate. Ownership verification completes for all supplied sessions before any persisted event is read.

## Compatibility

The adapter uses structural methods already implemented by the practice repositories:

- load_session(session_id)
- list_events(session_id)

It does not require a migration or direct learner SQL index.

## Out of scope

- learner-to-session enumeration
- direct WHERE learner_pseudonym = ... query
- schema/index migration
- endpoint registration
- Render configuration
- production classroom roster/tenant authorization
- provider/LLM calls

## Next milestone

A later milestone may bind this adapter to the authenticated M5.1 API with a server-side persistence runtime. A separate learner-session index should only be introduced if product requirements need cross-session lookup without caller-supplied session IDs.
