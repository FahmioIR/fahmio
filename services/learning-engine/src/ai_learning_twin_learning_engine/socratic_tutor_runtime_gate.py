from __future__ import annotations

import base64
import concurrent.futures
import hashlib
import hmac
import json
import os
import sqlite3
import threading
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Callable, Mapping

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel

from ai_learning_twin_learning_engine.socratic_tutor import (
    SocraticTutorRequest,
    _choose_response,
)
from ai_learning_twin_learning_engine.socratic_tutor_groq_provider import (
    GroqGptOss120bProvider,
)
from ai_learning_twin_learning_engine.socratic_tutor_provider import (
    ProviderDraft,
    TutorGenerationProvider,
    run_provider_guarded,
)


RUNTIME_POLICY_VERSION = "m4-auth-budget-runtime-0.1"

LIVE_ENABLED_ENV = "ALT_TUTOR_LIVE_ENABLED"
AUTH_SECRET_ENV = "ALT_TUTOR_AUTH_SECRET"
RUNTIME_DB_ENV = "ALT_TUTOR_RUNTIME_DB"
RATE_LIMIT_ENV = "ALT_TUTOR_REQUESTS_PER_MINUTE"
DAILY_TOKEN_BUDGET_ENV = "ALT_TUTOR_DAILY_TOKEN_BUDGET"
TOKEN_RESERVATION_ENV = "ALT_TUTOR_TOKEN_RESERVATION"
PROVIDER_TIMEOUT_ENV = "ALT_TUTOR_PROVIDER_TIMEOUT_SECONDS"
CIRCUIT_FAILURES_ENV = "ALT_TUTOR_CIRCUIT_FAILURE_THRESHOLD"
CIRCUIT_COOLDOWN_ENV = "ALT_TUTOR_CIRCUIT_COOLDOWN_SECONDS"
GROQ_KEY_ENV = "GROQ_API_KEY"


class ControlledTutorResponse(BaseModel):
    tutor_message_fa: str
    policy_version: str = RUNTIME_POLICY_VERSION
    llm_provider: str
    model_name: str
    authenticated_user_id: str
    fallback_reason: str | None = None
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    rate_limit_remaining: int
    daily_token_budget_remaining: int
    answer_revealed: bool = False
    synthetic: bool = True
    production_eligible: bool = False
    high_stakes_eligible: bool = False


@dataclass(frozen=True)
class RuntimeSettings:
    live_enabled: bool
    auth_secret: str
    runtime_db: str
    requests_per_minute: int = 6
    daily_token_budget: int = 12000
    token_reservation: int = 2048
    provider_timeout_seconds: float = 20.0
    circuit_failure_threshold: int = 3
    circuit_cooldown_seconds: int = 60

    @classmethod
    def from_environ(
        cls,
        environ: Mapping[str, str] | None = None,
    ) -> "RuntimeSettings":
        values = os.environ if environ is None else environ

        def integer(name: str, default: int, minimum: int = 1) -> int:
            raw = values.get(name, "").strip()
            if not raw:
                return default
            parsed = int(raw)
            if parsed < minimum:
                raise ValueError(f"{name} must be >= {minimum}")
            return parsed

        def number(name: str, default: float, minimum: float = 0.1) -> float:
            raw = values.get(name, "").strip()
            if not raw:
                return default
            parsed = float(raw)
            if parsed < minimum:
                raise ValueError(f"{name} must be >= {minimum}")
            return parsed

        return cls(
            live_enabled=values.get(LIVE_ENABLED_ENV, "").strip() == "1",
            auth_secret=values.get(AUTH_SECRET_ENV, "").strip(),
            runtime_db=values.get(RUNTIME_DB_ENV, "").strip(),
            requests_per_minute=integer(RATE_LIMIT_ENV, 6),
            daily_token_budget=integer(DAILY_TOKEN_BUDGET_ENV, 12000),
            token_reservation=integer(TOKEN_RESERVATION_ENV, 2048),
            provider_timeout_seconds=number(PROVIDER_TIMEOUT_ENV, 20.0),
            circuit_failure_threshold=integer(CIRCUIT_FAILURES_ENV, 3),
            circuit_cooldown_seconds=integer(CIRCUIT_COOLDOWN_ENV, 60),
        )


@dataclass(frozen=True)
class AuthenticatedUser:
    user_id: str
    expires_at: int


@dataclass(frozen=True)
class Reservation:
    user_id: str
    day_key: str
    minute_key: str
    reserved_tokens: int
    requests_remaining: int
    tokens_remaining_after_reservation: int


def _b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _b64url_decode(raw: str) -> bytes:
    padding = "=" * (-len(raw) % 4)
    return base64.urlsafe_b64decode(raw + padding)


def issue_runtime_token(
    *,
    user_id: str,
    expires_at: int,
    secret: str,
) -> str:
    if not user_id or len(user_id) > 128:
        raise ValueError("user_id must be 1..128 characters")
    if len(secret) < 32:
        raise ValueError("secret must be at least 32 characters")

    payload = json.dumps(
        {"sub": user_id, "exp": int(expires_at)},
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")

    encoded = _b64url_encode(payload)
    signature = hmac.new(
        secret.encode("utf-8"),
        encoded.encode("ascii"),
        hashlib.sha256,
    ).digest()

    return encoded + "." + _b64url_encode(signature)


def authenticate_runtime_token(
    authorization: str | None,
    *,
    secret: str,
    now: int | None = None,
) -> AuthenticatedUser:
    if len(secret) < 32:
        raise HTTPException(
            status_code=503,
            detail="runtime_auth_not_configured",
        )

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="runtime_auth_required",
        )

    token = authorization[7:].strip()
    parts = token.split(".")

    if len(parts) != 2:
        raise HTTPException(status_code=401, detail="runtime_auth_invalid")

    encoded, encoded_signature = parts

    try:
        provided = _b64url_decode(encoded_signature)
        expected = hmac.new(
            secret.encode("utf-8"),
            encoded.encode("ascii"),
            hashlib.sha256,
        ).digest()

        if not hmac.compare_digest(provided, expected):
            raise ValueError("signature")

        payload = json.loads(_b64url_decode(encoded).decode("utf-8"))
        user_id = str(payload["sub"]).strip()
        expires_at = int(payload["exp"])
    except Exception as exc:
        raise HTTPException(
            status_code=401,
            detail="runtime_auth_invalid",
        ) from exc

    current = int(time.time()) if now is None else int(now)

    if not user_id or expires_at <= current:
        raise HTTPException(
            status_code=401,
            detail="runtime_auth_expired",
        )

    return AuthenticatedUser(
        user_id=user_id,
        expires_at=expires_at,
    )


def _integer_token_value(value: object) -> int:
    try:
        return max(0, int(value or 0))
    except (TypeError, ValueError):
        return 0


def _provider_usage(
    provider: TutorGenerationProvider,
    draft: ProviderDraft,
) -> tuple[int, int, int]:
    def from_mapping(value: object) -> tuple[int, int, int] | None:
        if not isinstance(value, Mapping):
            return None

        prompt = _integer_token_value(
            value.get("prompt_tokens", value.get("input_tokens", 0))
        )
        completion = _integer_token_value(
            value.get(
                "completion_tokens",
                value.get("output_tokens", 0),
            )
        )
        total = _integer_token_value(
            value.get("total_tokens", prompt + completion)
        )

        if total or prompt or completion:
            return prompt, completion, total

        return None

    for candidate in (draft, provider):
        prompt = _integer_token_value(
            getattr(candidate, "prompt_tokens", 0)
        )
        completion = _integer_token_value(
            getattr(candidate, "completion_tokens", 0)
        )
        total = _integer_token_value(
            getattr(candidate, "total_tokens", prompt + completion)
        )

        if total or prompt or completion:
            return prompt, completion, total

        for attribute in (
            "last_usage",
            "usage",
            "last_token_usage",
        ):
            mapped = from_mapping(
                getattr(candidate, attribute, None)
            )
            if mapped is not None:
                return mapped

    return 0, 0, 0

class SqliteRuntimeQuotaStore:
    def __init__(self, path: str) -> None:
        if not path:
            raise ValueError("runtime quota DB path is required")

        self.path = str(Path(path))
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            self.path,
            timeout=5,
            isolation_level=None,
        )
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS tutor_runtime_minute_usage (
                    user_id TEXT NOT NULL,
                    minute_key TEXT NOT NULL,
                    request_count INTEGER NOT NULL,
                    PRIMARY KEY (user_id, minute_key)
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS tutor_runtime_daily_usage (
                    user_id TEXT NOT NULL,
                    day_key TEXT NOT NULL,
                    token_count INTEGER NOT NULL,
                    PRIMARY KEY (user_id, day_key)
                )
                """
            )

    def reserve(
        self,
        *,
        user_id: str,
        now: float,
        requests_per_minute: int,
        daily_token_budget: int,
        token_reservation: int,
    ) -> Reservation:
        instant = datetime.fromtimestamp(now, tz=UTC)
        minute_key = instant.strftime("%Y-%m-%dT%H:%M")
        day_key = instant.strftime("%Y-%m-%d")

        with self._lock, self._connect() as connection:
            connection.execute("BEGIN IMMEDIATE")

            minute_row = connection.execute(
                """
                SELECT request_count
                FROM tutor_runtime_minute_usage
                WHERE user_id = ? AND minute_key = ?
                """,
                (user_id, minute_key),
            ).fetchone()

            minute_count = (
                int(minute_row["request_count"])
                if minute_row is not None
                else 0
            )

            if minute_count >= requests_per_minute:
                connection.execute("ROLLBACK")
                raise HTTPException(
                    status_code=429,
                    detail="runtime_rate_limit_exceeded",
                )

            daily_row = connection.execute(
                """
                SELECT token_count
                FROM tutor_runtime_daily_usage
                WHERE user_id = ? AND day_key = ?
                """,
                (user_id, day_key),
            ).fetchone()

            daily_tokens = (
                int(daily_row["token_count"])
                if daily_row is not None
                else 0
            )

            if daily_tokens + token_reservation > daily_token_budget:
                connection.execute("ROLLBACK")
                raise HTTPException(
                    status_code=429,
                    detail="runtime_daily_token_budget_exceeded",
                )

            connection.execute(
                """
                INSERT INTO tutor_runtime_minute_usage(
                    user_id,
                    minute_key,
                    request_count
                )
                VALUES (?, ?, 1)
                ON CONFLICT(user_id, minute_key)
                DO UPDATE SET request_count = request_count + 1
                """,
                (user_id, minute_key),
            )

            connection.execute(
                """
                INSERT INTO tutor_runtime_daily_usage(
                    user_id,
                    day_key,
                    token_count
                )
                VALUES (?, ?, ?)
                ON CONFLICT(user_id, day_key)
                DO UPDATE SET token_count = token_count + excluded.token_count
                """,
                (user_id, day_key, token_reservation),
            )

            connection.execute("COMMIT")

        return Reservation(
            user_id=user_id,
            day_key=day_key,
            minute_key=minute_key,
            reserved_tokens=token_reservation,
            requests_remaining=max(
                0,
                requests_per_minute - minute_count - 1,
            ),
            tokens_remaining_after_reservation=max(
                0,
                daily_token_budget - daily_tokens - token_reservation,
            ),
        )

    def reconcile(
        self,
        reservation: Reservation,
        *,
        actual_tokens: int,
        daily_token_budget: int,
    ) -> int:
        actual = max(0, int(actual_tokens))
        delta = actual - reservation.reserved_tokens

        with self._lock, self._connect() as connection:
            connection.execute("BEGIN IMMEDIATE")

            row = connection.execute(
                """
                SELECT token_count
                FROM tutor_runtime_daily_usage
                WHERE user_id = ? AND day_key = ?
                """,
                (reservation.user_id, reservation.day_key),
            ).fetchone()

            current = int(row["token_count"]) if row is not None else 0
            new_value = max(0, current + delta)

            if new_value > daily_token_budget:
                connection.execute("ROLLBACK")
                raise RuntimeError(
                    "provider usage exceeded reserved daily token budget"
                )

            connection.execute(
                """
                UPDATE tutor_runtime_daily_usage
                SET token_count = ?
                WHERE user_id = ? AND day_key = ?
                """,
                (
                    new_value,
                    reservation.user_id,
                    reservation.day_key,
                ),
            )

            connection.execute("COMMIT")

        return max(0, daily_token_budget - new_value)

    def release_tokens(
        self,
        reservation: Reservation,
        *,
        daily_token_budget: int,
    ) -> int:
        return self.reconcile(
            reservation,
            actual_tokens=0,
            daily_token_budget=daily_token_budget,
        )


class CircuitBreaker:
    def __init__(
        self,
        *,
        failure_threshold: int,
        cooldown_seconds: int,
        clock: Callable[[], float],
    ) -> None:
        self.failure_threshold = failure_threshold
        self.cooldown_seconds = cooldown_seconds
        self.clock = clock
        self.failures = 0
        self.open_until = 0.0
        self._lock = threading.Lock()

    def allow(self) -> bool:
        with self._lock:
            now = self.clock()

            if self.open_until and now < self.open_until:
                return False

            if self.open_until and now >= self.open_until:
                self.failures = 0
                self.open_until = 0.0

            return True

    def success(self) -> None:
        with self._lock:
            self.failures = 0
            self.open_until = 0.0

    def failure(self) -> None:
        with self._lock:
            self.failures += 1

            if self.failures >= self.failure_threshold:
                self.open_until = self.clock() + self.cooldown_seconds


class RuntimeGate:
    def __init__(
        self,
        *,
        settings: RuntimeSettings,
        store: SqliteRuntimeQuotaStore,
        provider_factory: Callable[[], TutorGenerationProvider],
        clock: Callable[[], float] = time.time,
        breaker: CircuitBreaker | None = None,
    ) -> None:
        self.settings = settings
        self.store = store
        self.provider_factory = provider_factory
        self.clock = clock
        self.breaker = breaker or CircuitBreaker(
            failure_threshold=settings.circuit_failure_threshold,
            cooldown_seconds=settings.circuit_cooldown_seconds,
            clock=clock,
        )

    def _fallback(
        self,
        request: SocraticTutorRequest,
        *,
        user: AuthenticatedUser,
        reservation: Reservation | None,
        reason: str,
    ) -> ControlledTutorResponse:
        deterministic = _choose_response(request)

        tokens_remaining = self.settings.daily_token_budget

        if reservation is not None:
            tokens_remaining = self.store.release_tokens(
                reservation,
                daily_token_budget=self.settings.daily_token_budget,
            )

        return ControlledTutorResponse(
            tutor_message_fa=deterministic.tutor_message_fa,
            llm_provider="none",
            model_name="m4-socratic-tutor-0.1",
            authenticated_user_id=user.user_id,
            fallback_reason=reason,
            rate_limit_remaining=(
                reservation.requests_remaining
                if reservation is not None
                else self.settings.requests_per_minute
            ),
            daily_token_budget_remaining=tokens_remaining,
        )

    def respond(
        self,
        request: SocraticTutorRequest,
        *,
        authorization: str | None,
    ) -> ControlledTutorResponse:
        user = authenticate_runtime_token(
            authorization,
            secret=self.settings.auth_secret,
            now=int(self.clock()),
        )

        if not self.settings.live_enabled:
            return self._fallback(
                request,
                user=user,
                reservation=None,
                reason="live_provider_disabled",
            )

        reservation = self.store.reserve(
            user_id=user.user_id,
            now=self.clock(),
            requests_per_minute=self.settings.requests_per_minute,
            daily_token_budget=self.settings.daily_token_budget,
            token_reservation=self.settings.token_reservation,
        )

        if not self.breaker.allow():
            return self._fallback(
                request,
                user=user,
                reservation=reservation,
                reason="provider_circuit_open",
            )

        try:
            provider = self.provider_factory()

            executor = concurrent.futures.ThreadPoolExecutor(
                max_workers=1
            )
            future = executor.submit(
                run_provider_guarded,
                provider=provider,
                request=request,
            )

            try:
                draft: ProviderDraft = future.result(
                    timeout=self.settings.provider_timeout_seconds
                )
            finally:
                executor.shutdown(
                    wait=False,
                    cancel_futures=True,
                )

            (
                prompt_tokens,
                completion_tokens,
                total_tokens,
            ) = _provider_usage(provider, draft)

            if total_tokens <= 0:
                raise RuntimeError(
                    "provider token usage is unavailable"
                )

            remaining = self.store.reconcile(
                reservation,
                actual_tokens=total_tokens,
                daily_token_budget=self.settings.daily_token_budget,
            )

            self.breaker.success()

            return ControlledTutorResponse(
                tutor_message_fa=draft.tutor_message_fa,
                llm_provider=str(draft.provider_name),
                model_name=str(draft.model_name),
                authenticated_user_id=user.user_id,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
                rate_limit_remaining=reservation.requests_remaining,
                daily_token_budget_remaining=remaining,
            )
        except concurrent.futures.TimeoutError:
            self.breaker.failure()
            return self._fallback(
                request,
                user=user,
                reservation=reservation,
                reason="provider_timeout",
            )
        except HTTPException:
            raise
        except Exception:
            self.breaker.failure()
            return self._fallback(
                request,
                user=user,
                reservation=reservation,
                reason="provider_error",
            )


def _default_gate() -> RuntimeGate:
    settings = RuntimeSettings.from_environ()

    if settings.live_enabled and not settings.runtime_db:
        raise RuntimeError(
            "ALT_TUTOR_RUNTIME_DB is required when live provider is enabled"
        )

    runtime_db = settings.runtime_db or ":memory:"
    store = SqliteRuntimeQuotaStore(runtime_db)

    def provider_factory() -> TutorGenerationProvider:
        api_key = os.getenv(GROQ_KEY_ENV, "").strip()

        if not api_key:
            raise RuntimeError("Groq provider key is not configured")

        return GroqGptOss120bProvider(api_key=api_key)

    return RuntimeGate(
        settings=settings,
        store=store,
        provider_factory=provider_factory,
    )


def create_socratic_tutor_runtime_router(
    gate: RuntimeGate | None = None,
) -> APIRouter:
    router = APIRouter(
        prefix="/v1/socratic-tutor",
        tags=["socratic-tutor-runtime"],
    )

    runtime_gate = gate or _default_gate()

    @router.post(
        "/live-respond",
        response_model=ControlledTutorResponse,
    )
    def live_respond(
        request: SocraticTutorRequest,
        authorization: str | None = Header(default=None),
    ) -> ControlledTutorResponse:
        return runtime_gate.respond(
            request,
            authorization=authorization,
        )

    return router
