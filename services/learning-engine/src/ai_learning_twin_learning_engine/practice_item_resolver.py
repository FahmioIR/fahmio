from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel


PRACTICE_ITEM_RESOLVER_VERSION = "m3-practice-item-resolver-0.1"

PracticeActionType = Literal[
    "PREREQUISITE_REMEDIATION",
    "HINT",
    "SPACED_REVIEW",
    "HARDER_ITEM",
    "PARALLEL_ITEM",
]


class PracticeItemRecord(BaseModel):
    item_id: str
    skill_ids: tuple[str, ...]
    misconception_ids: tuple[str, ...] = ()
    difficulty: float | None = None
    hint_fa: str | None = None


class PracticeItemResolution(BaseModel):
    resolver_version: str = PRACTICE_ITEM_RESOLVER_VERSION
    action_type: PracticeActionType
    target_skill_id: str
    practice_item_id: str
    candidate_count: int
    distinct_variant_available: bool
    authored_hint_available: bool
    resolution_mode: str
    fallback_reason: str | None = None
    production_eligible: Literal[False] = False
    high_stakes_eligible: Literal[False] = False


def default_curriculum_root() -> Path:
    return (
        Path(__file__).resolve().parents[4]
        / "data"
        / "curriculum"
        / "ir"
        / "math"
        / "g8"
    )


def _diagnostic_dicts(value: Any) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []

    def visit(node: Any) -> None:
        if isinstance(node, dict):
            if (
                isinstance(node.get("id"), str)
                and isinstance(node.get("skill_ids"), list)
                and "prompt_fa" in node
                and "options_fa" in node
            ):
                found.append(node)
            for child in node.values():
                visit(child)
            return

        if isinstance(node, list):
            for child in node:
                visit(child)

    visit(value)
    return found


def _optional_difficulty(value: dict[str, Any]) -> float | None:
    for key in ("difficulty", "difficulty_band", "difficulty_level"):
        raw = value.get(key)
        if raw is None:
            continue
        try:
            return float(raw)
        except (TypeError, ValueError):
            raise ValueError(
                f"diagnostic {value.get('id')} has invalid {key}"
            ) from None
    return None


def _optional_hint(value: dict[str, Any]) -> str | None:
    for key in ("hint_fa", "hint", "scaffold_fa"):
        raw = value.get(key)
        if isinstance(raw, str) and raw.strip():
            return raw.strip()
    return None


class PracticeItemResolver:
    def __init__(self, items: tuple[PracticeItemRecord, ...]) -> None:
        if not items:
            raise ValueError("practice item catalog must not be empty")

        by_id: dict[str, PracticeItemRecord] = {}
        by_skill: dict[str, list[PracticeItemRecord]] = {}

        for item in items:
            if item.item_id in by_id:
                raise ValueError(
                    f"duplicate practice item id: {item.item_id}"
                )
            by_id[item.item_id] = item

            for skill_id in item.skill_ids:
                normalized = skill_id.strip()
                if not normalized:
                    raise ValueError(
                        f"practice item {item.item_id} has an empty skill id"
                    )
                by_skill.setdefault(normalized, []).append(item)

        self._by_id = by_id
        self._by_skill = {
            skill_id: tuple(
                sorted(records, key=lambda record: record.item_id)
            )
            for skill_id, records in by_skill.items()
        }

    @classmethod
    def from_curriculum_root(
        cls,
        root: Path,
    ) -> "PracticeItemResolver":
        files = sorted(root.glob("diagnostics*.json"))
        if not files:
            raise ValueError(
                f"no diagnostic catalogs were found under {root}"
            )

        records: list[PracticeItemRecord] = []

        for path in files:
            payload = json.loads(path.read_text(encoding="utf-8"))

            for value in _diagnostic_dicts(payload):
                item_id = str(value["id"]).strip()
                skill_ids = tuple(
                    str(skill_id).strip()
                    for skill_id in value["skill_ids"]
                    if str(skill_id).strip()
                )
                misconception_ids = tuple(
                    str(item).strip()
                    for item in value.get("misconception_ids", [])
                    if str(item).strip()
                )

                if not item_id or not skill_ids:
                    raise ValueError(
                        f"diagnostic catalog entry is incomplete in {path}"
                    )

                records.append(
                    PracticeItemRecord(
                        item_id=item_id,
                        skill_ids=skill_ids,
                        misconception_ids=misconception_ids,
                        difficulty=_optional_difficulty(value),
                        hint_fa=_optional_hint(value),
                    )
                )

        return cls(tuple(records))

    @property
    def item_count(self) -> int:
        return len(self._by_id)

    @property
    def skill_count(self) -> int:
        return len(self._by_skill)

    def items_for_skill(
        self,
        skill_id: str,
    ) -> tuple[PracticeItemRecord, ...]:
        return self._by_skill.get(skill_id.strip(), ())

    def resolve(
        self,
        *,
        action_type: PracticeActionType,
        target_skill_id: str,
        current_practice_item_id: str | None = None,
    ) -> PracticeItemResolution:
        target = target_skill_id.strip()
        if not target:
            raise ValueError("target_skill_id must not be empty")

        candidates = self.items_for_skill(target)
        if not candidates:
            raise LookupError(
                f"no practice item exists for target skill {target}"
            )

        current = None
        if current_practice_item_id:
            current = self._by_id.get(current_practice_item_id.strip())

        distinct = tuple(
            item
            for item in candidates
            if current is None or item.item_id != current.item_id
        )

        selected = candidates[0]
        resolution_mode = "target_skill_primary_item"
        fallback_reason: str | None = None

        if action_type == "PREREQUISITE_REMEDIATION":
            resolution_mode = "prerequisite_target_item"

        elif action_type == "SPACED_REVIEW":
            if current is not None and current in candidates:
                selected = current
            resolution_mode = "spaced_review_target_item"

        elif action_type == "HINT":
            if current is not None and current in candidates:
                selected = current

            if selected.hint_fa:
                resolution_mode = "authored_hint_same_item"
            else:
                resolution_mode = "same_item_hint_fallback"
                fallback_reason = (
                    "diagnostic_catalog_has_no_authored_hint_field"
                )

        elif action_type == "PARALLEL_ITEM":
            if distinct:
                selected = distinct[0]
                resolution_mode = "distinct_parallel_item"
            else:
                if current is not None and current in candidates:
                    selected = current
                resolution_mode = "same_item_parallel_fallback"
                fallback_reason = (
                    "only_one_diagnostic_item_exists_for_target_skill"
                )

        elif action_type == "HARDER_ITEM":
            harder: list[PracticeItemRecord] = []

            if current is not None and current.difficulty is not None:
                harder = sorted(
                    (
                        item
                        for item in distinct
                        if item.difficulty is not None
                        and item.difficulty > current.difficulty
                    ),
                    key=lambda item: (
                        item.difficulty
                        if item.difficulty is not None
                        else float("inf"),
                        item.item_id,
                    ),
                )

            if harder:
                selected = harder[0]
                resolution_mode = "difficulty_ranked_harder_item"
            elif distinct:
                selected = distinct[0]
                resolution_mode = "parallel_fallback_for_harder_action"
                fallback_reason = (
                    "diagnostic_catalog_has_no_usable_difficulty_metadata"
                )
            else:
                if current is not None and current in candidates:
                    selected = current
                resolution_mode = "same_item_harder_fallback"
                fallback_reason = (
                    "only_one_diagnostic_item_exists_for_target_skill"
                )

        else:
            raise ValueError(
                f"unsupported practice action type: {action_type}"
            )

        return PracticeItemResolution(
            action_type=action_type,
            target_skill_id=target,
            practice_item_id=selected.item_id,
            candidate_count=len(candidates),
            distinct_variant_available=any(
                item.item_id != selected.item_id
                for item in candidates
            ),
            authored_hint_available=bool(selected.hint_fa),
            resolution_mode=resolution_mode,
            fallback_reason=fallback_reason,
            production_eligible=False,
            high_stakes_eligible=False,
        )


def create_default_practice_item_resolver() -> PracticeItemResolver:
    return PracticeItemResolver.from_curriculum_root(
        default_curriculum_root()
    )
