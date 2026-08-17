from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from .teacher_intelligence import (
    LearnerTeacherIntelligenceSnapshot,
    TeacherIntelligenceEvidence,
    build_teacher_intelligence_snapshot,
)


from .teacher_intelligence_persistence import (
    PersistedEvidenceContractError,
    PersistedEvidenceNotFoundError,
    PersistedEvidenceScopeError,
    SessionScopedPracticeEvidenceRepository,
    build_discovered_persisted_teacher_intelligence_snapshot,
    build_persisted_teacher_intelligence_snapshot,
)

from .teacher_attention_queue import (
    TeacherAttentionCandidate,
    TeacherAttentionQueueResult,
    build_teacher_attention_queue,
)


TOKEN_VERSION = "m5.1-teacher-capability-v1"
MIN_SECRET_LENGTH = 32

router = APIRouter(
    prefix="/v1/teacher-intelligence",
    tags=["teacher-intelligence"],
)


MAX_TEACHER_CAPABILITY_LEARNERS = 100
MAX_TEACHER_OVERVIEW_LEARNERS = 10
MAX_TEACHER_OVERVIEW_SESSION_LIMIT = 25

class TeacherCapabilityClaims(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: str = TOKEN_VERSION
    sub: str = Field(min_length=1)
    role: str = "teacher"
    learner_ids: list[str] = Field(
        min_length=1,
        max_length=MAX_TEACHER_CAPABILITY_LEARNERS,
    )
    iat: int
    exp: int


class TeacherIntelligenceApiRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    learner_id: str = Field(min_length=1)
    evidence: list[TeacherIntelligenceEvidence]
    generated_at: datetime | None = None


class TeacherIntelligenceApiResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    teacher_id: str
    learner_id: str
    scope_verified: bool
    snapshot: LearnerTeacherIntelligenceSnapshot


class PersistedTeacherIntelligenceApiRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    learner_id: str = Field(min_length=1)
    session_ids: list[str] = Field(min_length=1)
    generated_at: datetime | None = None


class DiscoveredPersistedTeacherIntelligenceApiRequest(
    BaseModel
):
    model_config = ConfigDict(extra="forbid")

    learner_id: str = Field(min_length=1)
    session_limit: int = Field(
        default=100,
        ge=1,
        le=100,
    )
    generated_at: datetime | None = None


class BoundedMultiLearnerTeacherOverviewRequest(
    BaseModel
):
    model_config = ConfigDict(extra="forbid")

    learner_ids: list[str] = Field(
        min_length=1,
        max_length=MAX_TEACHER_OVERVIEW_LEARNERS,
    )
    session_limit: int = Field(
        default=25,
        ge=1,
        le=MAX_TEACHER_OVERVIEW_SESSION_LIMIT,
    )
    generated_at: datetime | None = None


class BoundedMultiLearnerTeacherOverviewItem(
    BaseModel
):
    learner_id: str
    status: str
    snapshot: LearnerTeacherIntelligenceSnapshot | None = None


class BoundedMultiLearnerTeacherOverviewResponse(
    BaseModel
):
    teacher_id: str
    scope_verified: bool
    requested_count: int
    snapshot_count: int
    no_evidence_count: int
    items: list[
        BoundedMultiLearnerTeacherOverviewItem
    ]


_persisted_repository: (
    SessionScopedPracticeEvidenceRepository | None
) = None


def configure_teacher_intelligence_persistence(
    repository: SessionScopedPracticeEvidenceRepository | None,
) -> None:
    global _persisted_repository

    _persisted_repository = repository


def _base64url_encode(value: bytes) -> str:
    return (
        base64.urlsafe_b64encode(value)
        .decode("ascii")
        .rstrip("=")
    )


def _base64url_decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)

    return base64.urlsafe_b64decode(
        value + padding
    )


def _json_bytes(value: dict[str, Any]) -> bytes:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _require_secret(secret: str) -> str:
    if len(secret) < MIN_SECRET_LENGTH:
        raise ValueError(
            "teacher capability secret must be at least "
            f"{MIN_SECRET_LENGTH} characters"
        )

    return secret


def _timestamp(value: datetime) -> int:
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)

    return int(
        value.astimezone(timezone.utc).timestamp()
    )


def issue_teacher_intelligence_token(
    *,
    teacher_id: str,
    learner_ids: list[str],
    expires_at: datetime,
    secret: str,
    issued_at: datetime | None = None,
) -> str:
    _require_secret(secret)

    teacher_id = teacher_id.strip()

    if not teacher_id:
        raise ValueError("teacher_id is required")

    scoped_learner_ids = sorted(
        {
            learner_id.strip()
            for learner_id in learner_ids
            if learner_id.strip()
        }
    )

    if not scoped_learner_ids:
        raise ValueError(
            "at least one learner scope is required"
        )

    if issued_at is None:
        issued_at = datetime.now(timezone.utc)

    iat = _timestamp(issued_at)
    exp = _timestamp(expires_at)

    if exp <= iat:
        raise ValueError(
            "teacher capability expiry must be after issue time"
        )

    header = {
        "alg": "HS256",
        "typ": "ALT-TEACHER-CAPABILITY",
        "version": TOKEN_VERSION,
    }

    claims = TeacherCapabilityClaims(
        sub=teacher_id,
        learner_ids=scoped_learner_ids,
        iat=iat,
        exp=exp,
    )

    header_segment = _base64url_encode(
        _json_bytes(header)
    )

    claims_segment = _base64url_encode(
        _json_bytes(
            claims.model_dump()
        )
    )

    signing_input = (
        f"{header_segment}.{claims_segment}"
    ).encode("ascii")

    signature = hmac.new(
        secret.encode("utf-8"),
        signing_input,
        hashlib.sha256,
    ).digest()

    return (
        f"{header_segment}."
        f"{claims_segment}."
        f"{_base64url_encode(signature)}"
    )


def verify_teacher_intelligence_token(
    token: str,
    *,
    secret: str,
    now: datetime | None = None,
) -> TeacherCapabilityClaims:
    _require_secret(secret)

    parts = token.split(".")

    if len(parts) != 3:
        raise ValueError(
            "invalid teacher capability token format"
        )

    header_segment, claims_segment, signature_segment = parts

    signing_input = (
        f"{header_segment}.{claims_segment}"
    ).encode("ascii")

    expected_signature = hmac.new(
        secret.encode("utf-8"),
        signing_input,
        hashlib.sha256,
    ).digest()

    try:
        provided_signature = _base64url_decode(
            signature_segment
        )
    except Exception as exc:
        raise ValueError(
            "invalid teacher capability signature encoding"
        ) from exc

    if not hmac.compare_digest(
        expected_signature,
        provided_signature,
    ):
        raise ValueError(
            "invalid teacher capability signature"
        )

    try:
        header = json.loads(
            _base64url_decode(
                header_segment
            ).decode("utf-8")
        )

        raw_claims = json.loads(
            _base64url_decode(
                claims_segment
            ).decode("utf-8")
        )
    except Exception as exc:
        raise ValueError(
            "invalid teacher capability payload"
        ) from exc

    if (
        header.get("alg") != "HS256"
        or header.get("typ")
        != "ALT-TEACHER-CAPABILITY"
        or header.get("version")
        != TOKEN_VERSION
    ):
        raise ValueError(
            "invalid teacher capability header"
        )

    claims = TeacherCapabilityClaims.model_validate(
        raw_claims
    )

    if claims.version != TOKEN_VERSION:
        raise ValueError(
            "unsupported teacher capability version"
        )

    if claims.role != "teacher":
        raise ValueError(
            "teacher capability role is invalid"
        )

    if not claims.learner_ids:
        raise ValueError(
            "teacher capability has no learner scope"
        )

    if now is None:
        now = datetime.now(timezone.utc)

    now_timestamp = _timestamp(now)

    if claims.exp <= now_timestamp:
        raise ValueError(
            "teacher capability token expired"
        )

    return claims


def _enabled() -> bool:
    return (
        os.getenv(
            "ALT_TEACHER_INTELLIGENCE_ENABLED",
            "",
        )
        .strip()
        .lower()
        in {
            "1",
            "true",
            "yes",
            "on",
        }
    )


def _auth_secret() -> str | None:
    value = os.getenv(
        "ALT_TEACHER_INTELLIGENCE_AUTH_SECRET"
    )

    if value is None:
        return None

    value = value.strip()

    return value or None


def _http_error(
    *,
    status_code: int,
    code: str,
) -> HTTPException:
    return HTTPException(
        status_code=status_code,
        detail={"code": code},
    )


@router.post(
    "/snapshot",
    response_model=TeacherIntelligenceApiResponse,
)
def teacher_intelligence_snapshot(
    request: TeacherIntelligenceApiRequest,
    authorization: str | None = Header(
        default=None,
    ),
) -> TeacherIntelligenceApiResponse:
    if not _enabled():
        raise _http_error(
            status_code=404,
            code="teacher_intelligence_disabled",
        )

    secret = _auth_secret()

    if (
        secret is None
        or len(secret) < MIN_SECRET_LENGTH
    ):
        raise _http_error(
            status_code=503,
            code="teacher_intelligence_auth_not_configured",
        )

    if (
        authorization is None
        or not authorization.startswith(
            "Bearer "
        )
    ):
        raise _http_error(
            status_code=401,
            code="teacher_intelligence_auth_required",
        )

    token = authorization[
        len("Bearer "):
    ].strip()

    if not token:
        raise _http_error(
            status_code=401,
            code="teacher_intelligence_auth_required",
        )

    try:
        claims = verify_teacher_intelligence_token(
            token,
            secret=secret,
        )
    except ValueError:
        raise _http_error(
            status_code=401,
            code="teacher_intelligence_auth_invalid",
        )

    if request.learner_id not in claims.learner_ids:
        raise _http_error(
            status_code=403,
            code="teacher_intelligence_learner_out_of_scope",
        )

    try:
        snapshot = build_teacher_intelligence_snapshot(
            request.evidence,
            learner_id=request.learner_id,
            generated_at=request.generated_at,
        )
    except ValueError:
        raise _http_error(
            status_code=422,
            code="teacher_intelligence_evidence_learner_mismatch",
        )

    return TeacherIntelligenceApiResponse(
        teacher_id=claims.sub,
        learner_id=request.learner_id,
        scope_verified=True,
        snapshot=snapshot,
    )

@router.post(
    "/persisted-snapshot",
    response_model=TeacherIntelligenceApiResponse,
)
def persisted_teacher_intelligence_snapshot(
    request: PersistedTeacherIntelligenceApiRequest,
    authorization: str | None = Header(
        default=None,
    ),
) -> TeacherIntelligenceApiResponse:
    if not _enabled():
        raise _http_error(
            status_code=404,
            code="teacher_intelligence_disabled",
        )

    secret = _auth_secret()

    if (
        secret is None
        or len(secret) < MIN_SECRET_LENGTH
    ):
        raise _http_error(
            status_code=503,
            code="teacher_intelligence_auth_not_configured",
        )

    if (
        authorization is None
        or not authorization.startswith(
            "Bearer "
        )
    ):
        raise _http_error(
            status_code=401,
            code="teacher_intelligence_auth_required",
        )

    token = authorization[
        len("Bearer "):
    ].strip()

    if not token:
        raise _http_error(
            status_code=401,
            code="teacher_intelligence_auth_required",
        )

    try:
        claims = verify_teacher_intelligence_token(
            token,
            secret=secret,
        )
    except ValueError:
        raise _http_error(
            status_code=401,
            code="teacher_intelligence_auth_invalid",
        )

    if request.learner_id not in claims.learner_ids:
        raise _http_error(
            status_code=403,
            code="teacher_intelligence_learner_out_of_scope",
        )

    repository = _persisted_repository

    if repository is None:
        raise _http_error(
            status_code=503,
            code="teacher_intelligence_persistence_not_configured",
        )

    try:
        snapshot = (
            build_persisted_teacher_intelligence_snapshot(
                repository,
                learner_id=request.learner_id,
                session_ids=request.session_ids,
                generated_at=request.generated_at,
            )
        )
    except PersistedEvidenceNotFoundError:
        raise _http_error(
            status_code=404,
            code="teacher_intelligence_persisted_session_not_found",
        )
    except PersistedEvidenceScopeError:
        raise _http_error(
            status_code=403,
            code="teacher_intelligence_persisted_session_out_of_scope",
        )
    except PersistedEvidenceContractError:
        raise _http_error(
            status_code=500,
            code="teacher_intelligence_persisted_evidence_invalid",
        )

    return TeacherIntelligenceApiResponse(
        teacher_id=claims.sub,
        learner_id=request.learner_id,
        scope_verified=True,
        snapshot=snapshot,
    )

@router.post(
    "/discovered-persisted-snapshot",
    response_model=TeacherIntelligenceApiResponse,
)
def discovered_persisted_teacher_intelligence_snapshot(
    request: DiscoveredPersistedTeacherIntelligenceApiRequest,
    authorization: str | None = Header(default=None),
) -> TeacherIntelligenceApiResponse:
    if not _enabled():
        raise _http_error(
            status_code=404,
            code="teacher_intelligence_disabled",
        )

    secret = _auth_secret()

    if secret is None or len(secret) < MIN_SECRET_LENGTH:
        raise _http_error(
            status_code=503,
            code="teacher_intelligence_auth_not_configured",
        )

    if authorization is None or not authorization.startswith("Bearer "):
        raise _http_error(
            status_code=401,
            code="teacher_intelligence_auth_required",
        )

    token = authorization[len("Bearer "):].strip()

    if not token:
        raise _http_error(
            status_code=401,
            code="teacher_intelligence_auth_required",
        )

    try:
        claims = verify_teacher_intelligence_token(
            token,
            secret=secret,
        )
    except ValueError:
        raise _http_error(
            status_code=401,
            code="teacher_intelligence_auth_invalid",
        )

    if request.learner_id not in claims.learner_ids:
        raise _http_error(
            status_code=403,
            code="teacher_intelligence_learner_out_of_scope",
        )

    repository = _persisted_repository

    if repository is None:
        raise _http_error(
            status_code=503,
            code="teacher_intelligence_persistence_not_configured",
        )

    try:
        snapshot = build_discovered_persisted_teacher_intelligence_snapshot(
            repository,
            learner_id=request.learner_id,
            limit=request.session_limit,
            generated_at=request.generated_at,
        )
    except AttributeError:
        raise _http_error(
            status_code=503,
            code="teacher_intelligence_session_discovery_not_supported",
        )
    except PersistedEvidenceNotFoundError:
        raise _http_error(
            status_code=404,
            code="teacher_intelligence_persisted_sessions_not_found",
        )
    except PersistedEvidenceScopeError:
        raise _http_error(
            status_code=500,
            code="teacher_intelligence_session_discovery_scope_invariant",
        )
    except PersistedEvidenceContractError:
        raise _http_error(
            status_code=500,
            code="teacher_intelligence_persisted_evidence_invalid",
        )

    return TeacherIntelligenceApiResponse(
        teacher_id=claims.sub,
        learner_id=request.learner_id,
        scope_verified=True,
        snapshot=snapshot,
    )

@router.post(
    "/discovered-overview",
    response_model=BoundedMultiLearnerTeacherOverviewResponse,
)
def bounded_multi_learner_teacher_overview(
    request: BoundedMultiLearnerTeacherOverviewRequest,
    authorization: str | None = Header(
        default=None,
    ),
) -> BoundedMultiLearnerTeacherOverviewResponse:
    if not _enabled():
        raise _http_error(
            status_code=404,
            code="teacher_intelligence_disabled",
        )

    secret = _auth_secret()

    if (
        secret is None
        or len(secret) < MIN_SECRET_LENGTH
    ):
        raise _http_error(
            status_code=503,
            code="teacher_intelligence_auth_not_configured",
        )

    if (
        authorization is None
        or not authorization.startswith(
            "Bearer "
        )
    ):
        raise _http_error(
            status_code=401,
            code="teacher_intelligence_auth_required",
        )

    token = authorization[
        len("Bearer "):
    ].strip()

    if not token:
        raise _http_error(
            status_code=401,
            code="teacher_intelligence_auth_required",
        )

    try:
        claims = verify_teacher_intelligence_token(
            token,
            secret=secret,
        )
    except ValueError:
        raise _http_error(
            status_code=401,
            code="teacher_intelligence_auth_invalid",
        )

    learner_ids = [
        learner_id.strip()
        for learner_id in request.learner_ids
    ]

    if (
        any(
            not learner_id
            for learner_id in learner_ids
        )
        or len(set(learner_ids))
        != len(learner_ids)
    ):
        raise _http_error(
            status_code=422,
            code="teacher_intelligence_overview_learner_ids_invalid",
        )

    if any(
        learner_id not in claims.learner_ids
        for learner_id in learner_ids
    ):
        raise _http_error(
            status_code=403,
            code="teacher_intelligence_learner_out_of_scope",
        )

    repository = _persisted_repository

    if repository is None:
        raise _http_error(
            status_code=503,
            code="teacher_intelligence_persistence_not_configured",
        )

    items: list[
        BoundedMultiLearnerTeacherOverviewItem
    ] = []

    snapshot_count = 0
    no_evidence_count = 0

    for learner_id in learner_ids:
        try:
            snapshot = (
                build_discovered_persisted_teacher_intelligence_snapshot(
                    repository,
                    learner_id=learner_id,
                    limit=request.session_limit,
                    generated_at=request.generated_at,
                )
            )
        except AttributeError:
            raise _http_error(
                status_code=503,
                code="teacher_intelligence_session_discovery_not_supported",
            )
        except PersistedEvidenceNotFoundError:
            no_evidence_count += 1
            items.append(
                BoundedMultiLearnerTeacherOverviewItem(
                    learner_id=learner_id,
                    status="no_persisted_sessions",
                    snapshot=None,
                )
            )
            continue
        except PersistedEvidenceScopeError:
            raise _http_error(
                status_code=500,
                code="teacher_intelligence_session_discovery_scope_invariant",
            )
        except PersistedEvidenceContractError:
            raise _http_error(
                status_code=500,
                code="teacher_intelligence_persisted_evidence_invalid",
            )

        snapshot_count += 1

        items.append(
            BoundedMultiLearnerTeacherOverviewItem(
                learner_id=learner_id,
                status="ready",
                snapshot=snapshot,
            )
        )

    return BoundedMultiLearnerTeacherOverviewResponse(
        teacher_id=claims.sub,
        scope_verified=True,
        requested_count=len(learner_ids),
        snapshot_count=snapshot_count,
        no_evidence_count=no_evidence_count,
        items=items,
    )

class TeacherAttentionQueueApiResponse(
    BaseModel
):
    model_config = ConfigDict(
        extra="forbid"
    )

    teacher_id: str
    scope_verified: bool
    requested_count: int
    queue: TeacherAttentionQueueResult


@router.post(
    "/attention-queue",
    response_model=TeacherAttentionQueueApiResponse,
)
def teacher_attention_queue(
    request: BoundedMultiLearnerTeacherOverviewRequest,
    authorization: str | None = Header(
        default=None,
    ),
) -> TeacherAttentionQueueApiResponse:
    overview = bounded_multi_learner_teacher_overview(
        request=request,
        authorization=authorization,
    )

    candidates = [
        TeacherAttentionCandidate(
            learner_id=item.learner_id,
            status=item.status,
            snapshot=item.snapshot,
        )
        for item in overview.items
    ]

    queue = build_teacher_attention_queue(
        candidates
    )

    return TeacherAttentionQueueApiResponse(
        teacher_id=overview.teacher_id,
        scope_verified=overview.scope_verified,
        requested_count=overview.requested_count,
        queue=queue,
    )
