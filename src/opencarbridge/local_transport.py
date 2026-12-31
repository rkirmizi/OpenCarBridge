"""Offline/local transport policy primitives; no BLE or vehicle I/O."""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Literal


class PairingState(str, Enum):
    DISCONNECTED = "disconnected"
    PAIRED = "paired"
    REVOKED = "revoked"


TransportKind = Literal["local_ble", "remote_https", "none"]


@dataclass(frozen=True)
class LocalSession:
    session_id: str
    owner_id: str
    paired_at: datetime
    state: PairingState = PairingState.PAIRED


@dataclass(frozen=True)
class ReplayResult:
    accepted: bool
    reason: str | None = None


def authorize_replay(
    nonce: str,
    seen_nonces: frozenset[str],
    *,
    session_state: PairingState,
) -> ReplayResult:
    if session_state != PairingState.PAIRED:
        return ReplayResult(False, "session_not_paired")
    if not nonce.strip():
        return ReplayResult(False, "nonce_required")
    if nonce in seen_nonces:
        return ReplayResult(False, "replay_detected")
    return ReplayResult(True)


@dataclass(frozen=True)
class VehicleRequestPolicy:
    capability: str
    capability_validated: bool
    actuation_allowed: bool = False

    def allow(self) -> bool:
        return self.capability_validated and self.actuation_allowed
