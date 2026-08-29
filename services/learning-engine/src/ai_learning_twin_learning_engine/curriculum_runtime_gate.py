from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

RuntimeSurface = Literal["learn", "practice", "tutor"]


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _resolve_repo_root() -> Path:
    current = Path(__file__).resolve()
    for parent in current.parents:
        if (parent / "data" / "curriculum").is_dir():
            return parent
    raise RuntimeError("Could not locate Fahmio repository root.")


def _read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _normalize_state(value: str | None) -> str:
    return (value or "").strip().lower().replace("_", "-")


def _activation_enabled() -> bool:
    return os.getenv("FAHMIO_GRADE1_RUNTIME_ENABLED", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


@dataclass(frozen=True)
class RuntimeDecision:
    curriculum_id: str
    surface: RuntimeSurface
    lifecycle_state: str
    allowed: bool
    reason: str
    activation_enabled: bool
    audit_event: dict[str, Any]


class RuntimeDecisionResponse(BaseModel):
    curriculum_id: str
    surface: RuntimeSurface
    lifecycle_state: str
    allowed: bool
    reason: str
    activation_enabled: bool
    audit_event: dict[str, Any]


class CurriculumRuntimeGate:
    def __init__(
        self,
        *,
        gate_path: Path | None = None,
        catalog_path: Path | None = None,
    ) -> None:
        repo_root = _resolve_repo_root()
        self.gate_path = gate_path or (
            repo_root / "data" / "curriculum" / "runtime" / "curriculum-lifecycle-gate.json"
        )
        self.catalog_path = catalog_path or (
            repo_root / "data" / "curriculum" / "ir" / "repository" / "catalog.json"
        )

        self.gate = _read_json(self.gate_path)
        self.catalog = _read_json(self.catalog_path)

        self.curriculum_id = str(self.gate["curriculum_id"])
        self.allowed_states = {_normalize_state(item) for item in self.gate["allowed_states"]}
        self.forbidden_states = {
            _normalize_state(item) for item in self.gate["forbidden_states"]
        }

    def _catalog_entry(self, curriculum_id: str) -> dict[str, Any]:
        matches: list[dict[str, Any]] = []

        def visit(node: Any) -> None:
            if isinstance(node, dict):
                if node.get("curriculum_id") == curriculum_id:
                    matches.append(node)
                for value in node.values():
                    visit(value)
            elif isinstance(node, list):
                for value in node:
                    visit(value)

        visit(self.catalog)

        if not matches:
            raise KeyError(curriculum_id)

        return matches[0]

    @staticmethod
    def _entry_state(entry: dict[str, Any]) -> str:
        for key in ("lifecycle_state", "review_state", "state", "status"):
            value = entry.get(key)
            if isinstance(value, str) and value.strip():
                return _normalize_state(value)
        return "unknown"

    def decide(
        self,
        *,
        curriculum_id: str,
        surface: RuntimeSurface,
        lifecycle_state: str | None = None,
        activation_enabled: bool | None = None,
    ) -> RuntimeDecision:
        if curriculum_id != self.curriculum_id:
            raise KeyError(curriculum_id)

        entry = self._catalog_entry(curriculum_id)
        state = _normalize_state(lifecycle_state or self._entry_state(entry))
        enabled = _activation_enabled() if activation_enabled is None else activation_enabled

        if state in self.forbidden_states:
            allowed = False
            reason = "forbidden_lifecycle_state"
        elif state not in self.allowed_states:
            allowed = False
            reason = "lifecycle_state_not_permitted"
        elif not enabled:
            allowed = False
            reason = "feature_flag_disabled"
        else:
            allowed = True
            reason = "runtime_permitted"

        event = {
            "event": "curriculum_runtime_selection",
            "occurred_at": _utc_now(),
            "curriculum_id": curriculum_id,
            "surface": surface,
            "lifecycle_state": state,
            "activation_enabled": enabled,
            "decision": "allow" if allowed else "deny",
            "reason": reason,
        }

        return RuntimeDecision(
            curriculum_id=curriculum_id,
            surface=surface,
            lifecycle_state=state,
            allowed=allowed,
            reason=reason,
            activation_enabled=enabled,
            audit_event=event,
        )


def create_curriculum_runtime_router() -> APIRouter:
    router = APIRouter(prefix="/v1/runtime", tags=["curriculum-runtime"])
    gate = CurriculumRuntimeGate()

    @router.get(
        "/curriculum/{curriculum_id}/{surface}",
        response_model=RuntimeDecisionResponse,
    )
    def resolve_curriculum_runtime(
        curriculum_id: str,
        surface: RuntimeSurface,
    ) -> RuntimeDecisionResponse:
        try:
            decision = gate.decide(curriculum_id=curriculum_id, surface=surface)
        except KeyError as exc:
            raise HTTPException(
                status_code=404,
                detail=f"Unknown curriculum_id: {curriculum_id}",
            ) from exc

        return RuntimeDecisionResponse(
            curriculum_id=decision.curriculum_id,
            surface=decision.surface,
            lifecycle_state=decision.lifecycle_state,
            allowed=decision.allowed,
            reason=decision.reason,
            activation_enabled=decision.activation_enabled,
            audit_event=decision.audit_event,
        )

    return router

@dataclass(frozen=True)
class CurriculumSelectionDecision:
    curriculum_id: str
    state: str
    allowed: bool
    reason: str


ALLOWED_STATES = {"teacher-reviewed", "accepted"}


def select_curriculum(
    curriculum_id: str,
    state: str,
) -> CurriculumSelectionDecision:
    normalized_state = _normalize_state(state)
    allowed = normalized_state in ALLOWED_STATES

    return CurriculumSelectionDecision(
        curriculum_id=curriculum_id,
        state=normalized_state,
        allowed=allowed,
        reason=(
            "allowed lifecycle state"
            if allowed
            else "curriculum lifecycle state is not permitted"
        ),
    )
