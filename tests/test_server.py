import runpy
from pathlib import Path
from typing import Any

import pytest
import uvicorn

from opencarbridge import server


def test_development_server_defaults() -> None:
    options = server.server_options({"OCB_ENV": "development"})
    assert options == {
        "host": "127.0.0.1",
        "port": 8000,
        "ssl_certfile": None,
        "ssl_keyfile": None,
        "proxy_headers": False,
    }


def test_production_requires_valid_tls_files(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="requires TLS"):
        server.server_options({"OCB_ENV": "production"})

    certificate = tmp_path / "server.crt"
    private_key = tmp_path / "server.key"
    certificate.write_text("test certificate")
    private_key.write_text("test private key")
    options = server.server_options({
        "OCB_ENV": "production",
        "OCB_TLS_CERTFILE": str(certificate),
        "OCB_TLS_KEYFILE": str(private_key),
    })
    assert options["ssl_certfile"] == str(certificate)
    assert options["ssl_keyfile"] == str(private_key)


@pytest.mark.parametrize(
    "environment",
    [
        {"OCB_ENV": "unknown"},
        {"OCB_ENV": "development", "OCB_TLS_CERTFILE": "certificate"},
        {
            "OCB_ENV": "development",
            "OCB_TLS_CERTFILE": "/missing/certificate",
            "OCB_TLS_KEYFILE": "/missing/key",
        },
        {"OCB_ENV": "development", "OCB_PORT": "invalid"},
        {"OCB_ENV": "development", "OCB_PORT": "65536"},
        {"OCB_ENV": "development", "OCB_HOST": ""},
    ],
)
def test_invalid_server_options(environment: dict[str, str]) -> None:
    with pytest.raises(ValueError):
        server.server_options(environment)


def test_server_main_uses_validated_options(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: dict[str, Any] = {}

    def fake_run(app: str, **options: Any) -> None:
        captured["app"] = app
        captured["options"] = options

    monkeypatch.setenv("OCB_ENV", "development")
    monkeypatch.setattr(uvicorn, "run", fake_run)
    server.main()
    assert captured["app"] == "opencarbridge.api:app"
    assert captured["options"]["proxy_headers"] is False


def test_server_module_entrypoint(monkeypatch: pytest.MonkeyPatch) -> None:
    called = False

    def fake_run(app: str, **options: Any) -> None:
        nonlocal called
        called = True

    monkeypatch.setenv("OCB_ENV", "development")
    monkeypatch.setattr(uvicorn, "run", fake_run)
    runpy.run_module("opencarbridge.server", run_name="__main__")
    assert called
