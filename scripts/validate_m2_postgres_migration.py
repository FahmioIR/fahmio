from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


REQUIRED_SQL_FRAGMENTS = (
    "CREATE TABLE IF NOT EXISTS alt_m2_diagnostic_sessions",
    "CREATE TABLE IF NOT EXISTS alt_m2_diagnostic_events",
    "create_idempotency_key TEXT NOT NULL UNIQUE",
    "idempotency_key TEXT NOT NULL UNIQUE",
    "version BIGINT NOT NULL CHECK (version >= 0)",
    "purge_after TIMESTAMPTZ NOT NULL",
    "UNIQUE (session_id, sequence_no)",
    "ON DELETE CASCADE",
    "idx_alt_m2_sessions_purge_after",
    "idx_alt_m2_events_purge_after",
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
                f"required migration fragment missing: {fragment}"
            )

    for column in PROHIBITED_COLUMNS:
        column_pattern = re.compile(
            rf"(?im)^\s*{re.escape(column)}\s+"
        )
        if column_pattern.search(sql):
            raise RuntimeError(
                f"prohibited direct-PII column found: {column}"
            )

    contract = json.loads(
        contract_path.read_text(encoding="utf-8")
    )

    if contract["schema_version"] != "m2-postgres-persistence-0.1":
        raise RuntimeError("unexpected M2.4 contract schema version")

    if contract["provider_family"] != "postgresql":
        raise RuntimeError("provider_family must be postgresql")

    if contract["retention_days"] is not None:
        raise RuntimeError(
            "retention_days must remain unset until owner policy is chosen"
        )

    if not contract["requires_explicit_retention_policy_before_live_use"]:
        raise RuntimeError("retention policy must be fail-closed")

    if contract["live_database_provisioned"]:
        raise RuntimeError("M2.4 must not claim a live database")

    if contract["external_telemetry_export_enabled"]:
        raise RuntimeError("external telemetry export must remain disabled")

    if contract["direct_pii_allowed"]:
        raise RuntimeError("direct PII must remain prohibited")

    print("M2.4 PostgreSQL migration/retention contract validation: PASS")
    print("provider_family: postgresql")
    print("live_database_provisioned: false")
    print("retention_days: UNSET / REQUIRED BEFORE LIVE USE")
    print("direct_pii_allowed: false")
    print("external_telemetry_export_enabled: false")


if __name__ == "__main__":
    main()
