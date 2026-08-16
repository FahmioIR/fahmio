from __future__ import annotations

import os
from urllib.parse import urlsplit

PUBLIC_WEB_ORIGINS_ENV = "ALT_PUBLIC_WEB_ORIGINS"

DEFAULT_RUNTIME_CORS_ORIGINS = (
    "http://127.0.0.1:3000",
    "http://localhost:3000",
)


def _normalize_public_origin(value: str) -> str:
    candidate = value.strip()
    if not candidate:
        raise ValueError("Public web origin configuration contains an empty entry.")

    try:
        parsed = urlsplit(candidate)
        port = parsed.port
    except ValueError as exc:
        raise ValueError("Invalid public web origin configuration.") from exc

    if (
        parsed.scheme.lower() != "https"
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
        or parsed.path not in ("", "/")
        or port not in (None, 443)
    ):
        raise ValueError("Invalid public web origin configuration.")

    hostname = parsed.hostname.lower()
    if hostname in {"localhost", "127.0.0.1"}:
        raise ValueError("Public web origin must not be a loopback host.")

    return f"https://{hostname}"


def resolve_runtime_cors_origins(raw_public_origins: str | None = None) -> list[str]:
    raw = (
        os.getenv(PUBLIC_WEB_ORIGINS_ENV, "")
        if raw_public_origins is None
        else raw_public_origins
    )

    origins = list(DEFAULT_RUNTIME_CORS_ORIGINS)

    if not raw.strip():
        return origins

    for entry in raw.split(","):
        normalized = _normalize_public_origin(entry)
        if normalized not in origins:
            origins.append(normalized)

    return origins
