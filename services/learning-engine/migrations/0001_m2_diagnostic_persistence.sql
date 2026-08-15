-- AI Learning Twin M2.4
-- PostgreSQL persistence schema for diagnostic sessions/evidence.
-- Direct PII columns are intentionally absent.
-- Retention duration is supplied by deployment configuration, not hard-coded.

BEGIN;

CREATE TABLE IF NOT EXISTS alt_m2_diagnostic_sessions (
    session_id TEXT PRIMARY KEY,
    learner_pseudonym TEXT NOT NULL,
    create_idempotency_key TEXT NOT NULL UNIQUE,
    version BIGINT NOT NULL CHECK (version >= 0),
    status TEXT NOT NULL,
    answered_item_ids_json JSONB NOT NULL,
    mastery_json JSONB NOT NULL,
    algorithm_version TEXT NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    purge_after TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (learner_pseudonym ~ '^lrn_[A-Za-z0-9_-]{16,96}$')
);

CREATE TABLE IF NOT EXISTS alt_m2_diagnostic_events (
    event_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL
        REFERENCES alt_m2_diagnostic_sessions(session_id)
        ON DELETE CASCADE,
    idempotency_key TEXT NOT NULL UNIQUE,
    sequence_no INTEGER NOT NULL CHECK (sequence_no >= 1),
    event_json JSONB NOT NULL,
    event_sha256 CHAR(64) NOT NULL,
    occurred_at TIMESTAMPTZ NOT NULL,
    purge_after TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (session_id, sequence_no)
);

CREATE INDEX IF NOT EXISTS
    idx_alt_m2_sessions_purge_after
ON alt_m2_diagnostic_sessions(purge_after);

CREATE INDEX IF NOT EXISTS
    idx_alt_m2_events_session_sequence
ON alt_m2_diagnostic_events(session_id, sequence_no);

CREATE INDEX IF NOT EXISTS
    idx_alt_m2_events_purge_after
ON alt_m2_diagnostic_events(purge_after);

COMMIT;
