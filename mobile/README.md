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
