from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from pydantic import BaseModel, Field


PERSISTENCE_CONTRACT_VERSION = "m2-persistence-contract-0.1"


class SessionSnapshot(BaseModel):
    session_id: str = Field(min_length=1)
    learner_pseudonym: str = Field(min_length=1)
    version: int = Field(ge=0)
    status: str = Field(min_length=1)
    answered_item_ids: list[str] = Field(default_factory=list)
    mastery_json: str
    algorithm_version: str
    updated_at: str


class AppendEvidenceCommand(BaseModel):
    session_id: str = Field(min_length=1)
    expected_version: int = Field(ge=0)
    idempotency_key: str = Field(min_length=16, max_length=128)
    event_json: str
    next_snapshot: SessionSnapshot


@dataclass(frozen=True)
class PersistenceRequirements:
    contract_version: str = PERSISTENCE_CONTRACT_VERSION
    optimistic_concurrency_required: bool = True
    idempotency_required: bool = True
    append_only_evidence_required: bool = True
    atomic_event_and_snapshot_write_required: bool = True
    encrypted_at_rest_required: bool = True
    encrypted_in_transit_required: bool = True
    direct_pii_storage_prohibited: bool = True
    production_migration_required: bool = True


@runtime_checkable
class DiagnosticSessionRepository(Protocol):
    def create_session(
        self,
        snapshot: SessionSnapshot,
        *,
        idempotency_key: str,
    ) -> SessionSnapshot:
        ...

    def get_session(
        self,
        session_id: str,
    ) -> SessionSnapshot | None:
        ...

    def append_evidence_and_update_snapshot(
        self,
        command: AppendEvidenceCommand,
    ) -> SessionSnapshot:
        ...

    def list_events(
        self,
        session_id: str,
    ) -> list[str]:
        ...


def production_persistence_requirements() -> PersistenceRequirements:
    return PersistenceRequirements()
