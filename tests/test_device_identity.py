import hashlib

import pytest
from fastapi.testclient import TestClient

from opencarbridge.api import app

client = TestClient(app)


def test_device_auth(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OCB_DEVICE_ID", raising=False)
    monkeypatch.delenv("OCB_DEVICE_TOKEN_SHA256", raising=False)
    assert client.get("/v1/device/identity").status_code == 503
    monkeypatch.setenv("OCB_DEVICE_ID", "bench-device")
    monkeypatch.setenv(
        "OCB_DEVICE_TOKEN_SHA256", hashlib.sha256(b"test-only-token").hexdigest()
    )
    assert client.get("/v1/device/identity").status_code == 401
    for token in ("Bearer ", "Bearer wrong", "Basic wrong"):
        response = client.get("/v1/device/identity", headers={"Authorization": token})
        assert response.status_code == 401
    response = client.get(
        "/v1/device/identity", headers={"Authorization": "Bearer test-only-token"}
    )
    assert response.status_code == 200
    assert response.json() == {"device_id": "bench-device"}
