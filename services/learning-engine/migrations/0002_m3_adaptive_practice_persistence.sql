-- AI Learning Twin M3.2
-- PostgreSQL persistence schema for adaptive-practice sessions/evidence.
-- M2 diagnostic tables are intentionally not reused.
-- Direct PII columns are intentionally absent.
-- Retention duration is supplied by deployment configuration, not hard-coded.

BEGIN;

CREATE TABLE IF NOT EXISTS alt_m3_practice_sessions (
    session_id TEXT PRIMARY KEY,
    learner_pseudonym TEXT NOT NULL,
    create_idempotency_key TEXT NOT NULL UNIQUE,
    version BIGINT NOT NULL CHECK (version >= 0),
    status TEXT NOT NULL CHECK (status IN ('active', 'completed')),
    target_skill_id TEXT NOT NULL,
    mastery_probability DOUBLE PRECISION NOT NULL
        CHECK (mastery_probability >= 0.0 AND mastery_probability <= 1.0),
    confidence DOUBLE PRECISION NOT NULL
        CHECK (confidence >= 0.0 AND confidence <= 1.0),
    prerequisite_gaps_json JSONB NOT NULL,
    active_misconception_ids_json JSONB NOT NULL,
    consecutive_incorrect BIGINT NOT NULL
        CHECK (consecutive_incorrect >= 0),
    consecutive_correct BIGINT NOT NULL
        CHECK (consecutive_correct >= 0),
    successful_retrievals BIGINT NOT NULL
        CHECK (successful_retrievals >= 0),
    next_review_due_at TIMESTAMPTZ NULL,
    last_action_type TEXT NULL,
    policy_version TEXT NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    purge_after TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (learner_pseudonym ~ '^lrn_[A-Za-z0-9_-]{8,96}$'),
    CHECK (session_id ~ '^ses_[A-Za-z0-9_-]{8,96}$')
);

CREATE TABLE IF NOT EXISTS alt_m3_practice_events (
    event_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL
        REFERENCES alt_m3_practice_sessions(session_id)
        ON DELETE CASCADE,
    idempotency_key TEXT NOT NULL UNIQUE,
    sequence_no BIGINT NOT NULL CHECK (sequence_no >= 1),
    event_json JSONB NOT NULL,
    event_sha256 CHAR(64) NOT NULL,
    occurred_at TIMESTAMPTZ NOT NULL,
    purge_after TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (session_id, sequence_no)
);

CREATE INDEX IF NOT EXISTS
    idx_alt_m3_practice_sessions_purge_after
ON alt_m3_practice_sessions(purge_after);

CREATE INDEX IF NOT EXISTS
    idx_alt_m3_practice_sessions_learner
ON alt_m3_practice_sessions(learner_pseudonym);

CREATE INDEX IF NOT EXISTS
    idx_alt_m3_practice_events_session_sequence
ON alt_m3_practice_events(session_id, sequence_no);

CREATE INDEX IF NOT EXISTS
    idx_alt_m3_practice_events_purge_after
ON alt_m3_practice_events(purge_after);

COMMIT;
