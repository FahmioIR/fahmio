from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Literal, Mapping
from urllib.parse import urlsplit

from ai_learning_twin_learning_engine.adaptive_practice_evidence import (
    InMemoryPracticeEvidenceRepository,
    PracticeEvidenceRepository,
)
from ai_learning_twin_learning_engine.postgres_practice_persistence import (
    PostgresPracticeAdapterSettings,
    PostgresPracticeEvidenceRepository,
)


PRACTICE_RUNTIME_BINDING_VERSION = "m3-practice-runtime-binding-0.1"

BACKEND_ENV = "ALT_M35_PRACTICE_REPOSITORY"
DATABASE_URL_ENV = "ALT_M35_PRACTICE_DATABASE_URL"
RETENTION_DAYS_ENV = "ALT_M35_PRACTICE_RETENTION_DAYS"
STATEMENT_TIMEOUT_MS_ENV = "ALT_M35_PRACTICE_STATEMENT_TIMEOUT_MS"

PracticePersistenceBackend = Literal["memory", "postgres"]


@dataclass(frozen=True)
class PracticeRuntimeBinding:
    version: str
    backend: PracticePersistenceBackend
    repository: PracticeEvidenceRepository = field(repr=False)
    retention_days: int | None = None
    statement_timeout_ms: int | None = None
    secret_source: str | None = None


def _required_int(
    environ: Mapping[str, str],
    name: str,
    *,
    minimum: int,
    maximum: int,
) -> int:
    raw = environ.get(name, "").strip()
    if not raw:
        raise RuntimeError(
            f"{name} is required when PostgreSQL practice persistence is enabled"
        )

    try:
        parsed = int(raw)
    except ValueError:
        raise RuntimeError(f"{name} must be an integer") from None

    if not minimum <= parsed <= maximum:
        raise RuntimeError(
            f"{name} must be between {minimum} and {maximum}"
        )

    return parsed


def _optional_int(
    environ: Mapping[str, str],
    name: str,
    *,
    default: int,
    minimum: int,
    maximum: int,
) -> int:
    raw = environ.get(name, "").strip()
    if not raw:
        return default

    try:
        parsed = int(raw)
    except ValueError:
        raise RuntimeError(f"{name} must be an integer") from None

    if not minimum <= parsed <= maximum:
        raise RuntimeError(
            f"{name} must be between {minimum} and {maximum}"
        )

    return parsed


def _validate_database_url(database_url: str) -> None:
    parsed = urlsplit(database_url)

    if parsed.scheme.lower() not in {"postgresql", "postgres"}:
        raise RuntimeError(
            f"{DATABASE_URL_ENV} must use a PostgreSQL URI scheme"
        )

    if not parsed.hostname:
        raise RuntimeError(
            f"{DATABASE_URL_ENV} must include a database hostname"
        )

    if not parsed.path or parsed.path == "/":
        raise RuntimeError(
            f"{DATABASE_URL_ENV} must include a database name"
        )


def create_practice_runtime_binding(
    environ: Mapping[str, str] | None = None,
) -> PracticeRuntimeBinding:
    values = os.environ if environ is None else environ
    backend = values.get(BACKEND_ENV, "memory").strip().lower()

    if backend == "memory":
        return PracticeRuntimeBinding(
            version=PRACTICE_RUNTIME_BINDING_VERSION,
            backend="memory",
            repository=InMemoryPracticeEvidenceRepository(),
            retention_days=None,
            statement_timeout_ms=None,
            secret_source=None,
        )

    if backend != "postgres":
        raise RuntimeError(
            f"{BACKEND_ENV} must be either memory or postgres"
        )

    database_url = values.get(DATABASE_URL_ENV, "").strip()
    if not database_url:
        raise RuntimeError(
            f"{DATABASE_URL_ENV} is required when {BACKEND_ENV}=postgres"
        )

    _validate_database_url(database_url)

    retention_days = _required_int(
        values,
        RETENTION_DAYS_ENV,
        minimum=1,
        maximum=3650,
    )

    statement_timeout_ms = _optional_int(
        values,
        STATEMENT_TIMEOUT_MS_ENV,
        default=10_000,
        minimum=100,
        maximum=120_000,
    )

    try:
        import psycopg
    except ImportError as exc:
        raise RuntimeError(
            "psycopg runtime dependency is unavailable"
        ) from exc

    def connection_factory():
        return psycopg.connect(
            database_url,
            connect_timeout=15,
            application_name="ai-learning-twin-m3.5-practice-runtime",
        )

    repository = PostgresPracticeEvidenceRepository(
        connection_factory=connection_factory,
        settings=PostgresPracticeAdapterSettings(
            retention_days=retention_days,
            statement_timeout_ms=statement_timeout_ms,
        ),
    )

    return PracticeRuntimeBinding(
        version=PRACTICE_RUNTIME_BINDING_VERSION,
        backend="postgres",
        repository=repository,
        retention_days=retention_days,
        statement_timeout_ms=statement_timeout_ms,
        secret_source="process_environment",
    )
