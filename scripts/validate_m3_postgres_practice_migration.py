from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


REQUIRED_SQL_FRAGMENTS = (
    "CREATE TABLE IF NOT EXISTS alt_m3_practice_sessions",
    "CREATE TABLE IF NOT EXISTS alt_m3_practice_events",
    "create_idempotency_key TEXT NOT NULL UNIQUE",
    "idempotency_key TEXT NOT NULL UNIQUE",
    "version BIGINT NOT NULL CHECK (version >= 0)",
    "mastery_probability DOUBLE PRECISION NOT NULL",
    "confidence DOUBLE PRECISION NOT NULL",
    "prerequisite_gaps_json JSONB NOT NULL",
    "active_misconception_ids_json JSONB NOT NULL",
    "next_review_due_at TIMESTAMPTZ NULL",
    "purge_after TIMESTAMPTZ NOT NULL",
    "UNIQUE (session_id, sequence_no)",
    "ON DELETE CASCADE",
    "idx_alt_m3_practice_sessions_purge_after",
    "idx_alt_m3_practice_events_session_sequence",
    "idx_alt_m3_practice_events_purge_after",
)

PROHIBITED_COLUMNS = (
    "email",
    "phone",
    "mobile",
    "full_name",
    "first_name",
    "last_name",
    "national_id",
    "national_code",
    "birthdate",
    "date_of_birth",
    "address",
    "student_name",
    "teacher_name",
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--migration", required=True)
    parser.add_argument("--contract", required=True)
    args = parser.parse_args()

    migration_path = Path(args.migration).resolve()
    contract_path = Path(args.contract).resolve()

    sql = migration_path.read_text(encoding="utf-8")
    lowered = sql.lower()

    for fragment in REQUIRED_SQL_FRAGMENTS:
        if fragment.lower() not in lowered:
            raise RuntimeError(
                f"required M3.2 migration fragment missing: {fragment}"
            )

    for column in PROHIBITED_COLUMNS:
        pattern = re.compile(
            rf"(?im)^\s*{re.escape(column)}\s+"
        )
        if pattern.search(sql):
            raise RuntimeError(
                f"prohibited direct-PII column found: {column}"
            )

    if "alt_m2_diagnostic_sessions" in lowered:
        raise RuntimeError(
            "M3.2 migration must not alter/reuse M2 diagnostic sessions"
        )

    if "alt_m2_diagnostic_events" in lowered:
        raise RuntimeError(
            "M3.2 migration must not alter/reuse M2 diagnostic events"
        )

    contract = json.loads(
        contract_path.read_text(encoding="utf-8")
    )

    if contract["schema_version"] != "m3-postgres-practice-persistence-0.1":
        raise RuntimeError("unexpected M3.2 contract schema version")

    if contract["adapter_version"] != "m3-postgres-practice-adapter-0.1":
        raise RuntimeError("unexpected M3.2 adapter version")

    if contract["provider_family"] != "postgresql":
        raise RuntimeError("provider_family must be postgresql")

    if contract["live_database_provisioned"]:
        raise RuntimeError(
            "M3.2 must not claim a live database integration"
        )

    if contract["production_activation_allowed"]:
        raise RuntimeError(
            "M3.2 production activation must remain disabled"
        )

    if contract["retention_days"] is not None:
        raise RuntimeError(
            "retention_days must remain unset until M3.3 live policy binding"
        )

    if contract["direct_pii_allowed"]:
        raise RuntimeError("direct PII must remain prohibited")

    if contract["external_telemetry_export_enabled"]:
        raise RuntimeError(
            "external telemetry export must remain disabled"
        )

    if contract["m2_diagnostic_tables_reused"]:
        raise RuntimeError(
            "M3.2 must isolate practice persistence from M2 tables"
        )

    print("M3.2 PostgreSQL practice migration/contract validation: PASS")
    print("provider_family: postgresql")
    print("live_database_provisioned: false")
    print("retention_days: UNSET / REQUIRED BEFORE LIVE USE")
    print("direct_pii_allowed: false")
    print("m2_diagnostic_tables_reused: false")


if __name__ == "__main__":
    main()
