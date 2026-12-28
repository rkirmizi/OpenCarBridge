"""Fail-closed development diagnostics configuration."""
import os


def debug_enabled() -> bool:
    environment = os.getenv("OCB_ENV", "production")
    debug = os.getenv("OCB_DEBUG", "0")
    if environment not in {"development", "production"}:
        raise ValueError("Invalid OCB_ENV")
    if debug not in {"0", "1"}:
        raise ValueError("Invalid OCB_DEBUG")
    if debug == "1" and environment != "development":
        raise ValueError("Debug requires development environment")
    return debug == "1"
