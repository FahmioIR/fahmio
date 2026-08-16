from __future__ import annotations

import concurrent.futures
from dataclasses import dataclass

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from ai_learning_twin_learning_engine.socratic_tutor import (
    SocraticTutorRequest,
    _choose_response,
)
from ai_learning_twin_learning_engine.socratic_tutor_provider import (
    ProviderDraft,
)
from ai_learning_twin_learning_engine.socratic_tutor_runtime_gate import (
    CircuitBreaker,
    RuntimeGate,
    RuntimeSettings,
    SqliteRuntimeQuotaStore,
    create_socratic_tutor_runtime_router,
    issue_runtime_token,
)


SECRET = "m4-3-test-secret-that-is-longer-than-thirty-two-chars"
NOW = 1_800_000_000.0


def request() -> SocraticTutorRequest:
    return SocraticTutorRequest(
        session_id="ses_m43_test_12345678",
        target_skill_id="IR-MATH-G8-NUM-004",
        learner_message="یک راهنمایی بده",
        evidence_correct=None,
        misconception_ids=[],
        hint_level=0,
        mastery_probability=0.5,
        confidence=0.5,
        synthetic=True,
    )


def settings(
    tmp_path,
    *,
    enabled: bool = True,
    rate: int = 2,
    budget: int = 5000,
    reservation: int = 1000,
    timeout: float = 1.0,
    threshold: int = 2,
) -> RuntimeSettings:
    return RuntimeSettings(
        live_enabled=enabled,
        auth_secret=SECRET,
        runtime_db=str(tmp_path / "runtime.sqlite3"),
        requests_per_minute=rate,
        daily_token_budget=budget,
        token_reservation=reservation,
        provider_timeout_seconds=timeout,
        circuit_failure_threshold=threshold,
        circuit_cooldown_seconds=60,
    )


def token(user_id: str = "learner-001") -> str:
    return issue_runtime_token(
        user_id=user_id,
        expires_at=int(NOW) + 3600,
        secret=SECRET,
    )


@dataclass
class FakeProvider:
    calls: int = 0
    fail: bool = False
    reported_total_tokens: int = 300
    usage_enabled: bool = True
    reveal_answer: bool = False

    provider_name: str = "groq"
    model_name: str = "openai/gpt-oss-120b"
    requires_secret: bool = True
    external_call: bool = True

    @property
    def last_usage(self) -> dict[str, int]:
        if not self.usage_enabled:
            return {
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0,
            }

        prompt = min(200, self.reported_total_tokens)
        completion = max(0, self.reported_total_tokens - prompt)

        return {
            "prompt_tokens": prompt,
            "completion_tokens": completion,
            "total_tokens": self.reported_total_tokens,
        }

    def generate(self, req: SocraticTutorRequest) -> ProviderDraft:
        self.calls += 1

        if self.fail:
            raise RuntimeError("provider failed")

        baseline = _choose_response(req)

        return ProviderDraft(
            provider_name=self.provider_name,
            model_name=self.model_name,
            mode=baseline.mode,
            tutor_message_fa="اول مشخص کن مسئله از تو چه چیزی می‌خواهد؟",
            next_prompt_type=baseline.next_prompt_type,
            answer_revealed=self.reveal_answer,
            synthetic=True,
        )


def gate(tmp_path, provider: FakeProvider, **kwargs) -> RuntimeGate:
    cfg = settings(tmp_path, **kwargs)
    store = SqliteRuntimeQuotaStore(cfg.runtime_db)

    return RuntimeGate(
        settings=cfg,
        store=store,
        provider_factory=lambda: provider,
        clock=lambda: NOW,
    )


def test_live_provider_disabled_falls_back_without_provider_call(tmp_path) -> None:
    provider = FakeProvider()
    runtime = gate(tmp_path, provider, enabled=False)

    response = runtime.respond(
        request(),
        authorization=f"Bearer {token()}",
    )

    assert response.llm_provider == "none"
    assert response.fallback_reason == "live_provider_disabled"
    assert provider.calls == 0


def test_missing_authorization_is_rejected_before_provider(tmp_path) -> None:
    provider = FakeProvider()
    runtime = gate(tmp_path, provider)

    with pytest.raises(Exception) as exc:
        runtime.respond(request(), authorization=None)

    assert getattr(exc.value, "status_code", None) == 401
    assert provider.calls == 0


def test_valid_authenticated_live_request_uses_provider(tmp_path) -> None:
    provider = FakeProvider()
    runtime = gate(tmp_path, provider)

    response = runtime.respond(
        request(),
        authorization=f"Bearer {token()}",
    )

    assert response.llm_provider == "groq"
    assert response.authenticated_user_id == "learner-001"
    assert response.total_tokens == 300
    assert response.answer_revealed is False
    assert response.production_eligible is False
    assert response.high_stakes_eligible is False
    assert provider.calls == 1


def test_per_user_rate_limit_blocks_before_provider_call(tmp_path) -> None:
    provider = FakeProvider()
    runtime = gate(tmp_path, provider, rate=1)

    runtime.respond(
        request(),
        authorization=f"Bearer {token()}",
    )

    with pytest.raises(Exception) as exc:
        runtime.respond(
            request(),
            authorization=f"Bearer {token()}",
        )

    assert getattr(exc.value, "status_code", None) == 429
    assert provider.calls == 1


def test_rate_limit_is_scoped_per_authenticated_user(tmp_path) -> None:
    provider = FakeProvider()
    runtime = gate(tmp_path, provider, rate=1)

    first = runtime.respond(
        request(),
        authorization=f"Bearer {token('learner-a')}",
    )
    second = runtime.respond(
        request(),
        authorization=f"Bearer {token('learner-b')}",
    )

    assert first.authenticated_user_id == "learner-a"
    assert second.authenticated_user_id == "learner-b"
    assert provider.calls == 2


def test_daily_budget_blocks_before_provider_call(tmp_path) -> None:
    provider = FakeProvider(reported_total_tokens=300)
    runtime = gate(
        tmp_path,
        provider,
        budget=1000,
        reservation=1000,
        rate=5,
    )

    runtime.respond(
        request(),
        authorization=f"Bearer {token()}",
    )

    with pytest.raises(Exception) as exc:
        runtime.respond(
            request(),
            authorization=f"Bearer {token()}",
        )

    assert getattr(exc.value, "status_code", None) == 429
    assert provider.calls == 1


def test_unused_reserved_tokens_are_reconciled(tmp_path) -> None:
    provider = FakeProvider(reported_total_tokens=300)
    runtime = gate(
        tmp_path,
        provider,
        budget=2000,
        reservation=1000,
        rate=5,
    )

    response = runtime.respond(
        request(),
        authorization=f"Bearer {token()}",
    )

    assert response.daily_token_budget_remaining == 1700


def test_provider_failure_falls_back_and_releases_tokens(tmp_path) -> None:
    provider = FakeProvider(fail=True)
    runtime = gate(
        tmp_path,
        provider,
        budget=2000,
        reservation=1000,
    )

    response = runtime.respond(
        request(),
        authorization=f"Bearer {token()}",
    )

    assert response.llm_provider == "none"
    assert response.fallback_reason == "provider_error"
    assert response.daily_token_budget_remaining == 2000
    assert provider.calls == 1


def test_circuit_breaker_opens_after_threshold(tmp_path) -> None:
    provider = FakeProvider(fail=True)
    runtime = gate(
        tmp_path,
        provider,
        rate=10,
        threshold=2,
    )

    first = runtime.respond(
        request(),
        authorization=f"Bearer {token()}",
    )
    second = runtime.respond(
        request(),
        authorization=f"Bearer {token()}",
    )
    third = runtime.respond(
        request(),
        authorization=f"Bearer {token()}",
    )

    assert first.fallback_reason == "provider_error"
    assert second.fallback_reason == "provider_error"
    assert third.fallback_reason == "provider_circuit_open"
    assert provider.calls == 2


def test_router_exposes_separate_authenticated_live_endpoint(tmp_path) -> None:
    provider = FakeProvider()
    runtime = gate(tmp_path, provider)

    app = FastAPI()
    app.include_router(create_socratic_tutor_runtime_router(runtime))
    client = TestClient(app)

    response = client.post(
        "/v1/socratic-tutor/live-respond",
        headers={"Authorization": f"Bearer {token()}"},
        json=request().model_dump(),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["llm_provider"] == "groq"
    assert body["authenticated_user_id"] == "learner-001"


def test_expired_token_is_rejected(tmp_path) -> None:
    provider = FakeProvider()
    runtime = gate(tmp_path, provider)

    expired = issue_runtime_token(
        user_id="learner-001",
        expires_at=int(NOW) - 1,
        secret=SECRET,
    )

    with pytest.raises(Exception) as exc:
        runtime.respond(
            request(),
            authorization=f"Bearer {expired}",
        )

    assert getattr(exc.value, "status_code", None) == 401
    assert provider.calls == 0


def test_tampered_token_is_rejected(tmp_path) -> None:
    provider = FakeProvider()
    runtime = gate(tmp_path, provider)

    valid = token()
    tampered = valid[:-1] + ("A" if valid[-1] != "A" else "B")

    with pytest.raises(Exception) as exc:
        runtime.respond(
            request(),
            authorization=f"Bearer {tampered}",
        )

    assert getattr(exc.value, "status_code", None) == 401
    assert provider.calls == 0

def test_provider_without_usage_falls_back_fail_closed(tmp_path) -> None:
    provider = FakeProvider(usage_enabled=False)
    runtime = gate(tmp_path, provider)

    response = runtime.respond(
        request(),
        authorization=f"Bearer {token()}",
    )

    assert response.llm_provider == "none"
    assert response.fallback_reason == "provider_error"
    assert response.daily_token_budget_remaining == 5000
    assert provider.calls == 1


def test_provider_boundary_violation_falls_back(tmp_path) -> None:
    provider = FakeProvider(reveal_answer=True)
    runtime = gate(tmp_path, provider)

    response = runtime.respond(
        request(),
        authorization=f"Bearer {token()}",
    )

    assert response.llm_provider == "none"
    assert response.fallback_reason == "provider_error"
    assert response.answer_revealed is False
    assert provider.calls == 1


def test_disabled_default_router_creates_no_runtime_files(
    tmp_path,
    monkeypatch,
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("ALT_TUTOR_LIVE_ENABLED", raising=False)
    monkeypatch.delenv("ALT_TUTOR_RUNTIME_DB", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setenv("ALT_TUTOR_AUTH_SECRET", SECRET)

    create_socratic_tutor_runtime_router()

    assert not (tmp_path / ".runtime").exists()
