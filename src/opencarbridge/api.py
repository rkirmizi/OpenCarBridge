"""Local, synthetic-only API; not a production device endpoint."""
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Literal, Self
from uuid import UUID

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StrictBool, StrictFloat, StrictStr, model_validator

from sqlalchemy import Engine
from sqlalchemy.exc import SQLAlchemyError

from opencarbridge.can import Frame
from opencarbridge.config import debug_enabled
from opencarbridge.database import make_engine
from opencarbridge.device_identity import authenticate_device
from opencarbridge.models import TelemetryReading
from opencarbridge.storage import store_reading
from opencarbridge.telemetry import SyntheticAdapter, collect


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
