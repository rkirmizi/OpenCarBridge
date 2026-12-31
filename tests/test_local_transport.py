from opencarbridge.local_transport import (
    PairingState,
    VehicleRequestPolicy,
    authorize_replay,
)


def test_replay_requires_paired_session_and_unique_nonce() -> None:
    assert not authorize_replay("", frozenset(), session_state=PairingState.PAIRED).accepted
    assert not authorize_replay(
        "nonce", frozenset({"nonce"}), session_state=PairingState.PAIRED
    ).accepted
    assert not authorize_replay(
        "nonce", frozenset(), session_state=PairingState.REVOKED
    ).accepted
    assert authorize_replay(
        "fresh", frozenset(), session_state=PairingState.PAIRED
    ).accepted


def test_vehicle_request_policy_is_fail_closed() -> None:
    assert not VehicleRequestPolicy("windows", False, False).allow()
    assert not VehicleRequestPolicy("windows", True, False).allow()
    assert VehicleRequestPolicy("windows", True, True).allow()
