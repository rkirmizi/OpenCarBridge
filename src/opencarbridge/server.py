"""Run the API with fail-closed production TLS configuration."""
import os
from collections.abc import Mapping
from pathlib import Path
from typing import TypedDict

import uvicorn


class ServerOptions(TypedDict):
    host: str
    port: int
    ssl_certfile: str | None
    ssl_keyfile: str | None
    proxy_headers: bool


def server_options(environ: Mapping[str, str] | None = None) -> ServerOptions:
    values = os.environ if environ is None else environ
    environment = values.get("OCB_ENV", "production")
    if environment not in {"development", "production"}:
        raise ValueError("Invalid OCB_ENV")
    certificate = values.get("OCB_TLS_CERTFILE") or None
    private_key = values.get("OCB_TLS_KEYFILE") or None
    if (certificate is None) != (private_key is None):
        raise ValueError("OCB_TLS_CERTFILE and OCB_TLS_KEYFILE must be set together")
    if environment == "production" and certificate is None:
        raise ValueError("Production requires TLS certificate and key files")
    if certificate is not None and private_key is not None:
        if not Path(certificate).is_file() or not Path(private_key).is_file():
            raise ValueError("TLS certificate and key must be readable files")
    try:
        port = int(values.get("OCB_PORT", "8000"))
    except ValueError:
        raise ValueError("Invalid OCB_PORT") from None
    if not 1 <= port <= 65535:
        raise ValueError("Invalid OCB_PORT")
    host = values.get("OCB_HOST", "127.0.0.1")
    if not host:
        raise ValueError("Invalid OCB_HOST")
    return {
        "host": host,
        "port": port,
        "ssl_certfile": certificate,
        "ssl_keyfile": private_key,
        "proxy_headers": False,
    }


def main() -> None:
    uvicorn.run("opencarbridge.api:app", **server_options())


if __name__ == "__main__":
    main()
