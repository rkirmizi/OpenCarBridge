"""Local, synthetic-only API; not a production device endpoint."""
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Literal, Self, cast
from uuid import UUID

from fastapi import Depends, FastAPI, Header, HTTPException, Path, Query, Request
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StrictBool, StrictFloat, StrictStr, model_validator

from sqlalchemy import Engine
from sqlalchemy.exc import SQLAlchemyError
from starlette.middleware.base import RequestResponseEndpoint
from starlette.responses import JSONResponse, Response

from opencarbridge.can import Frame
from opencarbridge.config import debug_enabled
from opencarbridge.database import make_engine
from opencarbridge.device_identity import authenticate_device
from opencarbridge.models import TelemetryReading
from opencarbridge.pagination import decode_cursor, encode_cursor
from opencarbridge.profiles import ProfileReport, compare_vehicle_profile
from opencarbridge.profile_submissions import review_profile, submit_profile
from opencarbridge.storage import read_history, store_reading
from opencarbridge.telemetry import SyntheticAdapter, collect
from opencarbridge.user_identity import UserIdentity, authenticate_user
from opencarbridge.admin_identity import authenticate_admin
from opencarbridge.alerts import ThresholdPolicy
from opencarbridge.models import ProfileSubmission
from opencarbridge.threshold_storage import (
    evaluate_threshold_record,
    list_thresholds,
    put_threshold,
)


class Metric(BaseModel):
    version: Literal[1] = 1
    vehicle_id: str = "demo"
    metric: str
    value: float
    unit: str
    observed_at: datetime
    source: Literal["synthetic"] = "synthetic"
    quality: Literal["valid"] = "valid"


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    url = os.getenv("OCB_DATABASE_URL")
    engine = make_engine(url) if url else None
    application.state.engine = engine
    try:
        yield
    finally:
        application.state.engine = None
        if engine is not None:
            engine.dispose()


app = FastAPI(title="OpenCarBridge demo", version="0.1.0", lifespan=lifespan)
app.state.diagnostics_enabled = debug_enabled()


@app.middleware("http")
async def require_https(
    request: Request,
    call_next: RequestResponseEndpoint,
) -> Response:
    if os.getenv("OCB_ENV", "production") != "development" and request.url.scheme != "https":
        return JSONResponse(status_code=400, content={"detail": "HTTPS required"})
    return await call_next(request)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "mode": "synthetic"}


@app.get("/v1/demo/telemetry")
def telemetry() -> list[Metric]:
    frames = [Frame(1, bytes([0, 215]))]
    observed_at = datetime.now(timezone.utc)
    return [
        Metric(metric=r.name, value=r.value, unit=r.unit, observed_at=observed_at)
        for r in collect(frames, SyntheticAdapter())
    ]


@app.get("/v1/device/identity")
def device_identity(device_id: str = Depends(authenticate_device)) -> dict[str, str]:
    return {"device_id": device_id}


class IngestMetric(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    version: Literal[1]
    vehicle_id: str = Field(min_length=1)
    metric: str = Field(min_length=1)
    value: StrictFloat | StrictBool | StrictStr | None
    unit: str | None
    observed_at: AwareDatetime
    source: Literal["synthetic"]
    quality: Literal["valid", "unavailable", "invalid"]

    @model_validator(mode="after")
    def check_quality(self) -> Self:
        if (self.quality == "valid") != (self.value is not None):
            raise ValueError("Value must match reading quality")
        return self


class HistoryReading(BaseModel):
    version: int
    vehicle_id: str
    metric: str
    value: float | bool | str | None
    unit: str | None
    observed_at: AwareDatetime
    received_at: AwareDatetime
    source: str
    quality: str


class HistoryPage(BaseModel):
    items: list[HistoryReading]
    next_cursor: str | None


class ObservedProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    attributes: dict[str, StrictStr] = Field(min_length=1, max_length=128)

    @model_validator(mode="after")
    def validate_attributes(self) -> Self:
        if any(
            not key.strip() or len(key) > 128 or len(value) > 256
            for key, value in self.attributes.items()
        ):
            raise ValueError("Profile attribute names or values are invalid")
        return self


class CapabilityEvidenceResponse(BaseModel):
    capability: str
    status: str
    unit: str | None
    freshness_seconds: int | None
    evidence: dict[str, str]
    validated_at: AwareDatetime | None


class CapabilityCatalogResponse(BaseModel):
    revision: int | None
    provenance: dict[str, str]
    items: tuple[CapabilityEvidenceResponse, ...]


class CompatibilityResponse(BaseModel):
    status: Literal["exact", "partial", "unknown"]
    revision: int | None
    missing: tuple[str, ...]
    different: tuple[str, ...]
    extra: tuple[str, ...]
    provenance: dict[str, str]
    missing_evidence: tuple[str, ...]
    evidence: tuple[CapabilityEvidenceResponse, ...]


class ThresholdRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    code: StrictStr = Field(min_length=1, max_length=128)
    lower: StrictFloat | None = None
    upper: StrictFloat | None = None
    hysteresis: StrictFloat = 0.0


class ThresholdResponse(BaseModel):
    metric: str
    code: str
    lower: float | None
    upper: float | None
    hysteresis: float
    active: bool
    updated_at: AwareDatetime


class ThresholdEvaluateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    value: StrictFloat | None


class ThresholdEvaluateResponse(BaseModel):
    code: str
    active: bool
    observed_at: AwareDatetime
    transitioned: bool


class ProfileSubmissionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    variant_id: StrictStr = Field(min_length=1, max_length=128)
    revision: int = Field(gt=0)
    attributes: dict[str, StrictStr] = Field(min_length=1, max_length=128)
    required_capabilities: list[StrictStr] = Field(max_length=256)
    provenance: dict[str, StrictStr] = Field(min_length=1, max_length=128)


class ProfileSubmissionResponse(BaseModel):
    id: int
    variant_id: str
    revision: int
    status: Literal["submitted", "approved", "rejected"]
    submitted_by: str
    submitted_at: AwareDatetime


class ProfileReviewRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal["approved", "rejected"]


@app.get("/v1/user/identity")
def user_identity(identity: UserIdentity = Depends(authenticate_user)) -> dict[str, str]:
    return {"user_id": identity.user_id}


@app.get(
    "/v1/user/vehicles/{vehicle_id}/thresholds",
    response_model=list[ThresholdResponse],
)
def vehicle_thresholds(
    request: Request,
    vehicle_id: str = Path(min_length=1, max_length=128),
    identity: UserIdentity = Depends(authenticate_user),
) -> list[ThresholdResponse]:
    if vehicle_id not in identity.vehicle_ids:
        raise HTTPException(status_code=403, detail="Vehicle not authorized")
    engine: Engine | None = getattr(request.app.state, "engine", None)
    if engine is None:
        raise HTTPException(status_code=503, detail="Storage unavailable")
    try:
        rows = list_thresholds(engine, identity.user_id, vehicle_id)
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Storage unavailable") from None
    return [
        ThresholdResponse(
            metric=row.metric,
            code=row.code,
            lower=row.lower,
            upper=row.upper,
            hysteresis=row.hysteresis,
            active=row.active,
            updated_at=row.updated_at,
        )
        for row in rows
    ]


@app.put(
    "/v1/user/vehicles/{vehicle_id}/thresholds/{metric}",
    response_model=ThresholdResponse,
)
def put_vehicle_threshold(
    threshold: ThresholdRequest,
    request: Request,
    vehicle_id: str = Path(min_length=1, max_length=128),
    metric: str = Path(min_length=1, max_length=128),
    identity: UserIdentity = Depends(authenticate_user),
) -> ThresholdResponse:
    if vehicle_id not in identity.vehicle_ids:
        raise HTTPException(status_code=403, detail="Vehicle not authorized")
    engine: Engine | None = getattr(request.app.state, "engine", None)
    if engine is None:
        raise HTTPException(status_code=503, detail="Storage unavailable")
    try:
        policy = ThresholdPolicy(
            code=threshold.code,
            lower=threshold.lower,
            upper=threshold.upper,
            hysteresis=threshold.hysteresis,
        )
        row = put_threshold(
            engine,
            identity.user_id,
            vehicle_id,
            metric,
            policy,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from None
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Storage unavailable") from None
    return ThresholdResponse(
        metric=row.metric,
        code=row.code,
        lower=row.lower,
        upper=row.upper,
        hysteresis=row.hysteresis,
        active=row.active,
        updated_at=row.updated_at,
    )


@app.post(
    "/v1/user/vehicles/{vehicle_id}/thresholds/{metric}/{code}/evaluate",
    response_model=ThresholdEvaluateResponse,
)
def evaluate_vehicle_threshold(
    evaluation: ThresholdEvaluateRequest,
    request: Request,
    vehicle_id: str = Path(min_length=1, max_length=128),
    metric: str = Path(min_length=1, max_length=128),
    code: str = Path(min_length=1, max_length=128),
    identity: UserIdentity = Depends(authenticate_user),
) -> ThresholdEvaluateResponse:
    if vehicle_id not in identity.vehicle_ids:
        raise HTTPException(status_code=403, detail="Vehicle not authorized")
    engine: Engine | None = getattr(request.app.state, "engine", None)
    if engine is None:
        raise HTTPException(status_code=503, detail="Storage unavailable")
    observed_at = datetime.now(timezone.utc)
    try:
        active, transitioned, event = evaluate_threshold_record(
            engine,
            identity.user_id,
            vehicle_id,
            metric,
            code,
            evaluation.value,
            observed_at,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from None
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Storage unavailable") from None
    if event is None and not transitioned:
        rows = list_thresholds(engine, identity.user_id, vehicle_id)
        if not any(row.metric == metric and row.code == code for row in rows):
            raise HTTPException(status_code=404, detail="Threshold policy not found")
    return ThresholdEvaluateResponse(
        code=code,
        active=active,
        observed_at=observed_at,
        transitioned=transitioned,
    )


@app.post("/v1/admin/profile-submissions", response_model=ProfileSubmissionResponse)
def submit_vehicle_profile(
    submission: ProfileSubmissionRequest,
    request: Request,
    admin_id: str = Depends(authenticate_admin),
) -> ProfileSubmissionResponse:
    engine: Engine | None = getattr(request.app.state, "engine", None)
    if engine is None:
        raise HTTPException(status_code=503, detail="Storage unavailable")
    try:
        row = submit_profile(
            engine,
            submission.variant_id,
            submission.revision,
            submission.attributes,
            submission.required_capabilities,
            submission.provenance,
            admin_id,
        )
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from None
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Storage unavailable") from None
    return _profile_submission_response(row)


@app.post(
    "/v1/admin/profile-submissions/{submission_id}/review",
    response_model=ProfileSubmissionResponse,
)
def review_vehicle_profile(
    review: ProfileReviewRequest,
    request: Request,
    submission_id: int = Path(gt=0),
    admin_id: str = Depends(authenticate_admin),
) -> ProfileSubmissionResponse:
    engine: Engine | None = getattr(request.app.state, "engine", None)
    if engine is None:
        raise HTTPException(status_code=503, detail="Storage unavailable")
    try:
        row = review_profile(engine, submission_id, review.status, admin_id)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from None
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Storage unavailable") from None
    if row is None:
        raise HTTPException(status_code=404, detail="Submission not found")
    return _profile_submission_response(row)


def _profile_submission_response(row: ProfileSubmission) -> ProfileSubmissionResponse:
    return ProfileSubmissionResponse(
        id=row.id if row.id is not None else 0,
        variant_id=row.variant_id,
        revision=row.revision,
        status=cast(Literal["submitted", "approved", "rejected"], row.status),
        submitted_by=row.submitted_by,
        submitted_at=row.submitted_at,
    )


@app.post(
    "/v1/user/vehicles/{vehicle_id}/compatibility",
    response_model=CompatibilityResponse,
)
def vehicle_compatibility(
    observed: ObservedProfile,
    request: Request,
    vehicle_id: str = Path(min_length=1, max_length=128),
    identity: UserIdentity = Depends(authenticate_user),
) -> CompatibilityResponse:
    if vehicle_id not in identity.vehicle_ids:
        raise HTTPException(status_code=403, detail="Vehicle not authorized")
    engine: Engine | None = getattr(request.app.state, "engine", None)
    if engine is None:
        raise HTTPException(status_code=503, detail="Storage unavailable")
    try:
        report: ProfileReport = compare_vehicle_profile(
            engine, vehicle_id, observed.attributes
        )
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Storage unavailable") from None
    return CompatibilityResponse(
        status=report.comparison.status,
        revision=report.revision,
        missing=report.comparison.missing,
        different=report.comparison.different,
        extra=report.comparison.extra,
        provenance=report.provenance,
        missing_evidence=report.missing_evidence,
        evidence=tuple(
            CapabilityEvidenceResponse(
                capability=item.capability,
                status=item.status,
                unit=item.unit,
                freshness_seconds=item.freshness_seconds,
                evidence=item.evidence,
                validated_at=item.validated_at,
            )
            for item in report.evidence
        ),
    )


@app.get(
    "/v1/user/vehicles/{vehicle_id}/capabilities",
    response_model=CapabilityCatalogResponse,
)
def vehicle_capabilities(
    request: Request,
    vehicle_id: str = Path(min_length=1, max_length=128),
    identity: UserIdentity = Depends(authenticate_user),
) -> CapabilityCatalogResponse:
    if vehicle_id not in identity.vehicle_ids:
        raise HTTPException(status_code=403, detail="Vehicle not authorized")
    engine: Engine | None = getattr(request.app.state, "engine", None)
    if engine is None:
        raise HTTPException(status_code=503, detail="Storage unavailable")
    try:
        report: ProfileReport = compare_vehicle_profile(engine, vehicle_id, {})
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Storage unavailable") from None
    return CapabilityCatalogResponse(
        revision=report.revision,
        provenance=report.provenance,
        items=tuple(
            CapabilityEvidenceResponse(
                capability=item.capability,
                status=item.status,
                unit=item.unit,
                freshness_seconds=item.freshness_seconds,
                evidence=item.evidence,
                validated_at=item.validated_at,
            )
            for item in report.evidence
        ),
    )


@app.get("/v1/user/vehicles/{vehicle_id}/telemetry", response_model=HistoryPage)
def vehicle_history(
    request: Request,
    vehicle_id: str = Path(min_length=1, max_length=128),
    metric: str = Query(min_length=1, max_length=128),
    limit: int = Query(default=100, ge=1, le=100),
    cursor: str | None = Query(default=None, max_length=256),
    identity: UserIdentity = Depends(authenticate_user),
) -> HistoryPage:
    if vehicle_id not in identity.vehicle_ids:
        raise HTTPException(status_code=403, detail="Vehicle not authorized")
    engine: Engine | None = getattr(request.app.state, "engine", None)
    if engine is None:
        raise HTTPException(status_code=503, detail="Storage unavailable")
    decoded_cursor = decode_cursor(cursor) if cursor is not None else None
    try:
        readings = read_history(engine, vehicle_id, metric, limit + 1, decoded_cursor)
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Storage unavailable") from None
    next_cursor = None
    if len(readings) > limit:
        readings = readings[:limit]
        last_reading = readings[-1]
        if last_reading.id is None:
            raise HTTPException(status_code=503, detail="Storage unavailable")
        next_cursor = encode_cursor(last_reading.observed_at, last_reading.id)
    return HistoryPage(
        items=[
            HistoryReading(
                version=reading.version,
                vehicle_id=reading.vehicle_id,
                metric=reading.metric,
                value=reading.value,
                unit=reading.unit,
                observed_at=reading.observed_at,
                received_at=reading.received_at,
                source=reading.source,
                quality=reading.quality,
            )
            for reading in readings
        ],
        next_cursor=next_cursor,
    )


@app.post("/v1/device/telemetry")
def ingest(
    reading: IngestMetric,
    request: Request,
    idempotency_key: UUID = Header(alias="Idempotency-Key"),
    device_id: str = Depends(authenticate_device),
) -> dict[str, str]:
    vehicle_id = os.getenv("OCB_DEVICE_VEHICLE_ID")
    if not vehicle_id or reading.vehicle_id != vehicle_id:
        raise HTTPException(status_code=403, detail="Vehicle not assigned")
    engine: Engine | None = getattr(request.app.state, "engine", None)
    if engine is None:
        raise HTTPException(status_code=503, detail="Storage unavailable")
    record = TelemetryReading(
        device_id=device_id, vehicle_id=reading.vehicle_id, metric=reading.metric,
        idempotency_key=idempotency_key, version=reading.version,
        value=reading.value, unit=reading.unit,
        observed_at=reading.observed_at, received_at=datetime.now(timezone.utc),
        source=reading.source, quality=reading.quality,
    )
    try:
        stored = store_reading(engine, record)
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Storage unavailable") from None
    if not stored:
        raise HTTPException(status_code=409, detail="Duplicate telemetry request")
    return {"status": "stored", "device_id": device_id}
