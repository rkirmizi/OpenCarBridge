"""Local, synthetic-only API; not a production device endpoint."""
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Literal, Self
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
from opencarbridge.storage import read_history, store_reading
from opencarbridge.telemetry import SyntheticAdapter, collect
from opencarbridge.user_identity import UserIdentity, authenticate_user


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


@app.get("/v1/user/identity")
def user_identity(identity: UserIdentity = Depends(authenticate_user)) -> dict[str, str]:
    return {"user_id": identity.user_id}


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
