from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient

from ai_learning_twin_learning_engine.adaptive_practice_evidence import (
    InMemoryPracticeEvidenceRepository,
)
from ai_learning_twin_learning_engine.adaptive_practice_runtime import (
    create_adaptive_practice_runtime_router,
)
from ai_learning_twin_learning_engine.postgres_practice_persistence import (
    PostgresPracticeEvidenceRepository,
)
from ai_learning_twin_learning_engine.practice_item_resolver import (
    PRACTICE_ITEM_RESOLVER_VERSION,
    create_default_practice_item_resolver,
)
from ai_learning_twin_learning_engine.practice_runtime_binding import (
    BACKEND_ENV,
    DATABASE_URL_ENV,
    PRACTICE_RUNTIME_BINDING_VERSION,
    RETENTION_DAYS_ENV,
    create_practice_runtime_binding,
)


def test_default_runtime_binding_is_fresh_in_memory_repository() -> None:
    binding = create_practice_runtime_binding({})

    assert binding.version == PRACTICE_RUNTIME_BINDING_VERSION
    assert binding.backend == "memory"
    assert isinstance(
        binding.repository,
        InMemoryPracticeEvidenceRepository,
    )
    assert binding.retention_days is None
    assert binding.secret_source is None


def test_postgres_binding_requires_secret_and_retention() -> None:
    try:
        create_practice_runtime_binding(
            {
                BACKEND_ENV: "postgres",
                RETENTION_DAYS_ENV: "180",
            }
        )
    except RuntimeError as exc:
        assert DATABASE_URL_ENV in str(exc)
    else:
        raise AssertionError("missing database URL must fail closed")

    try:
        create_practice_runtime_binding(
            {
                BACKEND_ENV: "postgres",
                DATABASE_URL_ENV: "postgresql" + "://db.test/app",
            }
        )
    except RuntimeError as exc:
        assert RETENTION_DAYS_ENV in str(exc)
        assert "secret" not in str(exc)
    else:
        raise AssertionError("missing retention must fail closed")


def test_postgres_binding_is_lazy_and_does_not_expose_secret() -> None:
    database_url = "postgresql" + "://db.test/app"

    binding = create_practice_runtime_binding(
        {
            BACKEND_ENV: "postgres",
            DATABASE_URL_ENV: database_url,
            RETENTION_DAYS_ENV: "180",
        }
    )

    assert binding.backend == "postgres"
    assert binding.retention_days == 180
    assert binding.secret_source == "process_environment"
    assert isinstance(
        binding.repository,
        PostgresPracticeEvidenceRepository,
    )
    assert database_url not in repr(binding)
    assert DATABASE_URL_ENV not in repr(binding)


def test_invalid_postgres_uri_fails_without_echoing_secret() -> None:
    secret_value = "not-a-postgres-uri-super-secret"

    try:
        create_practice_runtime_binding(
            {
                BACKEND_ENV: "postgres",
                DATABASE_URL_ENV: secret_value,
                RETENTION_DAYS_ENV: "180",
            }
        )
    except RuntimeError as exc:
        assert "super-secret" not in str(exc)
        assert DATABASE_URL_ENV in str(exc)
    else:
        raise AssertionError("invalid database URL must fail closed")


def test_released_catalog_has_one_diagnostic_per_skill() -> None:
    resolver = create_default_practice_item_resolver()

    assert resolver.item_count == 98
    assert resolver.skill_count == 98

    items = resolver.items_for_skill("IR-MATH-G8-NUM-004")
    assert len(items) == 1
    assert items[0].item_id == "IR-MATH-G8-DIAG-CH01-004"


def test_parallel_and_harder_actions_report_honest_same_item_fallback() -> None:
    resolver = create_default_practice_item_resolver()
    item_id = "IR-MATH-G8-DIAG-CH01-004"

    parallel = resolver.resolve(
        action_type="PARALLEL_ITEM",
        target_skill_id="IR-MATH-G8-NUM-004",
        current_practice_item_id=item_id,
    )
    harder = resolver.resolve(
        action_type="HARDER_ITEM",
        target_skill_id="IR-MATH-G8-NUM-004",
        current_practice_item_id=item_id,
    )

    assert parallel.resolver_version == PRACTICE_ITEM_RESOLVER_VERSION
    assert parallel.practice_item_id == item_id
    assert parallel.candidate_count == 1
    assert parallel.distinct_variant_available is False
    assert parallel.resolution_mode == "same_item_parallel_fallback"
    assert (
        parallel.fallback_reason
        == "only_one_diagnostic_item_exists_for_target_skill"
    )

    assert harder.practice_item_id == item_id
    assert harder.candidate_count == 1
    assert harder.distinct_variant_available is False
    assert harder.resolution_mode == "same_item_harder_fallback"
    assert (
        harder.fallback_reason
        == "only_one_diagnostic_item_exists_for_target_skill"
    )


def test_hint_action_does_not_invent_authored_hint_content() -> None:
    resolver = create_default_practice_item_resolver()

    hint = resolver.resolve(
        action_type="HINT",
        target_skill_id="IR-MATH-G8-NUM-004",
        current_practice_item_id="IR-MATH-G8-DIAG-CH01-004",
    )

    assert hint.practice_item_id == "IR-MATH-G8-DIAG-CH01-004"
    assert hint.authored_hint_available is False
    assert hint.resolution_mode == "same_item_hint_fallback"
    assert (
        hint.fallback_reason
        == "diagnostic_catalog_has_no_authored_hint_field"
    )


def test_prerequisite_resolution_targets_prerequisite_skill_catalog() -> None:
    resolver = create_default_practice_item_resolver()

    resolution = resolver.resolve(
        action_type="PREREQUISITE_REMEDIATION",
        target_skill_id="IR-MATH-G8-NUM-001",
        current_practice_item_id="IR-MATH-G8-DIAG-CH01-004",
    )

    assert resolution.practice_item_id == "IR-MATH-G8-DIAG-CH01-001"
    assert resolution.resolution_mode == "prerequisite_target_item"
    assert resolution.production_eligible is False
    assert resolution.high_stakes_eligible is False


def test_runtime_resolve_item_endpoint_exposes_catalog_limitations() -> None:
    app = FastAPI()
    app.include_router(
        create_adaptive_practice_runtime_router(
            InMemoryPracticeEvidenceRepository(),
            persistence_backend="memory",
        )
    )

    with TestClient(app) as api:
        response = api.post(
            "/v1/adaptive-practice/resolve-item",
            json={
                "action_type": "PARALLEL_ITEM",
                "target_skill_id": "IR-MATH-G8-NUM-004",
                "current_practice_item_id": "IR-MATH-G8-DIAG-CH01-004",
                "synthetic": True,
            },
        )

    assert response.status_code == 200
    body = response.json()
    assert body["practice_item_id"] == "IR-MATH-G8-DIAG-CH01-004"
    assert body["candidate_count"] == 1
    assert body["distinct_variant_available"] is False
    assert body["production_eligible"] is False
    assert body["high_stakes_eligible"] is False


def test_runtime_resolve_item_rejects_non_synthetic_requests() -> None:
    app = FastAPI()
    app.include_router(
        create_adaptive_practice_runtime_router(
            InMemoryPracticeEvidenceRepository()
        )
    )

    with TestClient(app) as api:
        response = api.post(
            "/v1/adaptive-practice/resolve-item",
            json={
                "action_type": "SPACED_REVIEW",
                "target_skill_id": "IR-MATH-G8-NUM-004",
                "synthetic": False,
            },
        )

    assert response.status_code == 422
