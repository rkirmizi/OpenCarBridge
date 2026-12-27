"""Local, synthetic-only API; not a production device endpoint."""
from fastapi import FastAPI
from pydantic import BaseModel

from opencarbridge.can import Frame
from opencarbridge.telemetry import SyntheticAdapter, collect


class Metric(BaseModel):
    name: str
    value: float
    unit: str
    source: str = "synthetic"


app = FastAPI(title="OpenCarBridge demo", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "mode": "synthetic"}


@app.get("/v1/demo/telemetry")
def telemetry() -> list[Metric]:
    frames = [Frame(1, bytes([0, 215]))]
    return [
        Metric(name=r.name, value=r.value, unit=r.unit)
        for r in collect(frames, SyntheticAdapter())
    ]
