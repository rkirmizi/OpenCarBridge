# Mobile

[Project home](../README.md) | [Turkish project home](../README.tr.md)

## Architecture decision: Flutter

**Status:** accepted for the shared iOS/Android client.

**Context:** both platforms need the same accessible dashboard and transport
state presentation; no mobile implementation existed.

**Decision:** use Flutter and keep backend/BLE transport behind future interfaces.
The first screen is deliberately synthetic and display-only: it shows explicit
disconnected, stale and unavailable states, and keeps OEM warnings separate from
user-threshold alerts. It exposes no vehicle controls and does not connect to a
backend or BLE device.

**Consequences:** one presentation codebase and accessibility layer serve both
targets. Pairing, revocation, secure configuration, real device transport and
platform builds remain unvalidated.

See [installation and build commands](INSTALL.md).

## Synthetic state example

The dashboard intentionally presents four kinds of information separately:

| State | User-facing meaning |
|---|---|
| Disconnected | No authenticated local or remote session |
| Fresh | Observation is inside the configured freshness window |
| Stale | Observation is old; it must not be presented as current |
| Unavailable | A reading or capability is missing or not validated |

OEM warnings are retained as OEM source/severity signals. Configurable
application thresholds are separate. The dashboard has no controls, BLE
pairing, backend credentials or CAN actions.

The transport package contains a fail-closed Dart policy boundary for local BLE,
remote HTTPS and revoked/disconnected states. It does not open a socket, pair a
device or transmit a vehicle command. Real BLE plugin integration, permissions
and device validation remain pending.
