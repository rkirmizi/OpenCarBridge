"""Local, synthetic-only API; not a production device endpoint."""
from datetime import datetime, timezone
from typing import Literal

from fastapi import Depends, FastAPI
from pydantic import BaseModel

from opencarbridge.can import Frame
from opencarbridge.device_identity import authenticate_device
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


app = FastAPI(title="OpenCarBridge demo", version="0.1.0")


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
