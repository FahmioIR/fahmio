from __future__ import annotations

import argparse
import json
import time
import uuid
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

TARGET_SKILL_ID = "IR-MATH-G8-NUM-004"
PRACTICE_ITEM_ID = "IR-MATH-G8-DIAG-CH01-004"


def _json_request(
    url: str,
    *,
    method: str = "GET",
    payload: dict[str, Any] | None = None,
    attempts: int = 12,
) -> dict[str, Any]:
    body = None
    headers = {"Accept": "application/json"}

    if payload is not None:
        body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        headers["Content-Type"] = "application/json"

    last_error: Exception | None = None

    for attempt in range(1, attempts + 1):
        try:
            request = Request(url, data=body, headers=headers, method=method)
            with urlopen(request, timeout=45) as response:
                if response.status < 200 or response.status >= 300:
                    raise RuntimeError(f"unexpected HTTP status {response.status}")
                return json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, RuntimeError) as exc:
            last_error = exc
            if attempt == attempts:
                break
            time.sleep(min(15, attempt * 2))

    raise RuntimeError("public persistence probe request failed") from last_error


def _assert_session_response(
    payload: dict[str, Any],
    *,
    expected_backend: str,
    expected_session_id: str,
    expected_version: int,
) -> None:
    if payload.get("persistence_backend") != expected_backend:
        raise RuntimeError("unexpected persistence backend")

    if payload.get("session_id") != expected_session_id:
        raise RuntimeError("unexpected session id")

    if int(payload.get("version", -1)) != expected_version:
        raise RuntimeError("unexpected practice session version")

    if payload.get("production_eligible") is not False:
        raise RuntimeError("production eligibility changed")

    if payload.get("high_stakes_eligible") is not False:
        raise RuntimeError("high-stakes eligibility changed")


def create_probe_state(api_url: str) -> dict[str, Any]:
    token = uuid.uuid4().hex[:24]

    return {
        "schema_version": "m3.6-public-persistence-probe-1.0",
        "api_url": api_url.rstrip("/"),
        "session_id": f"ses_m36_{token}",
        "learner_pseudonym": f"lrn_m36_{token}",
        "create_idempotency_key": f"idem_m36_create_{token}",
        "event_id": f"evt_m36_{token}",
        "event_idempotency_key": f"idem_m36_event_{token}",
        "target_skill_id": TARGET_SKILL_ID,
        "practice_item_id": PRACTICE_ITEM_ID,
    }


def create_and_append(
    state: dict[str, Any],
    *,
    expected_backend: str,
) -> dict[str, Any]:
    api_url = str(state["api_url"]).rstrip("/")
    session_id = str(state["session_id"])

    created = _json_request(
        f"{api_url}/v1/adaptive-practice/sessions",
        method="POST",
        payload={
            "session_id": session_id,
            "learner_pseudonym": state["learner_pseudonym"],
            "create_idempotency_key": state["create_idempotency_key"],
            "target_skill_id": state["target_skill_id"],
            "mastery_probability": 0.55,
            "confidence": 0.60,
            "prerequisite_gaps": [],
            "synthetic": True,
        },
    )

    _assert_session_response(
        created,
        expected_backend=expected_backend,
        expected_session_id=session_id,
        expected_version=0,
    )

    updated = _json_request(
        f"{api_url}/v1/adaptive-practice/sessions/{session_id}/evidence",
        method="POST",
        payload={
            "expected_version": 0,
            "event_id": state["event_id"],
            "idempotency_key": state["event_idempotency_key"],
            "practice_item_id": state["practice_item_id"],
            "correct": True,
            "mastery_probability": 0.72,
            "confidence": 0.81,
            "misconception_ids": [],
            "synthetic": True,
        },
    )

    _assert_session_response(
        updated,
        expected_backend=expected_backend,
        expected_session_id=session_id,
        expected_version=1,
    )

    events = _json_request(
        f"{api_url}/v1/adaptive-practice/sessions/{session_id}/events"
    )

    if int(events.get("count", -1)) != 1:
        raise RuntimeError("expected exactly one practice event")

    return {
        "stage": "created_and_appended",
        "persistence_backend": expected_backend,
        "session_id": session_id,
        "version": 1,
        "event_count": 1,
        "production_eligible": False,
        "high_stakes_eligible": False,
    }


def verify_after_restart(
    state: dict[str, Any],
    *,
    expected_backend: str,
) -> dict[str, Any]:
    api_url = str(state["api_url"]).rstrip("/")
    session_id = str(state["session_id"])

    loaded = _json_request(
        f"{api_url}/v1/adaptive-practice/sessions/{session_id}"
    )

    _assert_session_response(
        loaded,
        expected_backend=expected_backend,
        expected_session_id=session_id,
        expected_version=1,
    )

    events = _json_request(
        f"{api_url}/v1/adaptive-practice/sessions/{session_id}/events"
    )

    if int(events.get("count", -1)) != 1:
        raise RuntimeError("persisted event count changed after restart")

    return {
        "stage": "verified_after_restart",
        "persistence_backend": expected_backend,
        "session_id": session_id,
        "version": 1,
        "event_count": 1,
        "production_eligible": False,
        "high_stakes_eligible": False,
    }


def _write_state(path: Path, state: dict[str, Any]) -> None:
    path.write_text(
        json.dumps(state, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="M3.6 public synthetic persistence proof"
    )
    parser.add_argument("--api-url", required=True)
    parser.add_argument("--state-file", required=True)
    parser.add_argument(
        "--expected-backend",
        choices=("memory", "postgres"),
        required=True,
    )
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()

    state_path = Path(args.state_file)

    if args.verify_only:
        state = json.loads(state_path.read_text(encoding="utf-8"))
        result = verify_after_restart(
            state,
            expected_backend=args.expected_backend,
        )
    else:
        state = create_probe_state(args.api_url)
        _write_state(state_path, state)
        result = create_and_append(
            state,
            expected_backend=args.expected_backend,
        )

    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
