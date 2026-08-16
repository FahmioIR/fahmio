from __future__ import annotations

import pytest

from ai_learning_twin_learning_engine.runtime_cors import (
    DEFAULT_RUNTIME_CORS_ORIGINS,
    resolve_runtime_cors_origins,
)


def test_default_runtime_cors_is_loopback_only(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ALT_PUBLIC_WEB_ORIGINS", raising=False)
    assert resolve_runtime_cors_origins() == list(DEFAULT_RUNTIME_CORS_ORIGINS)


def test_exact_https_public_origin_is_added() -> None:
    assert resolve_runtime_cors_origins(
        "https://fahmio-alpha-web-amirmotefaker.onrender.com"
    ) == [
        "http://127.0.0.1:3000",
        "http://localhost:3000",
        "https://fahmio-alpha-web-amirmotefaker.onrender.com",
    ]


def test_multiple_origins_are_normalized_and_deduplicated() -> None:
    origins = resolve_runtime_cors_origins(
        "https://Example.COM/, https://example.com, https://fahmio.ir/"
    )
    assert origins[-2:] == ["https://example.com", "https://fahmio.ir"]


@pytest.mark.parametrize(
    "value",
    [
        "http://example.com",
        "https://user:pass@example.com",
        "https://example.com/path",
        "https://example.com?token=secret",
        "https://localhost",
        "not-a-url",
    ],
)
def test_unsafe_public_origins_fail_closed_without_echo(value: str) -> None:
    with pytest.raises(ValueError) as caught:
        resolve_runtime_cors_origins(value)

    assert value not in str(caught.value)
    assert "secret" not in str(caught.value)
