# OpenCarBridge documentation

[Project home](../README.md) | [Turkish project home](../README.tr.md)

OpenCarBridge is in pre-alpha. Documentation describes working software,
engineering proposals and safety gates; it does not authorize vehicle
installation or actuation.

## Product and vehicle

- [Project readiness](PROJECT_STATUS.md)
- [Supported vehicles](vehicles.md)
- [Pajero IV concept](vehicles/pajero-iv.md)
- [Sorento XM concept](vehicles/sorento-xm.md)
- [Vehicle compatibility policy](vehicle-compatibility.md)

## Run and develop

- [Installation](../INSTALL.md)
- [Development workflow](development.md)
- [Backend API](../backend/README.md)
- [Flutter dashboard](../mobile/README.md)
- [Firmware core](../firmware/README.md)
- [Contracts](../contracts/README.md)
- [Infrastructure](../infra/README.md)
- [PostgreSQL integration](postgres-integration.md)
- [SQLModel notes](sqlmodel.md)

## Architecture and telemetry

- [Telemetry and alert behavior](telemetry.md)
- [Telemetry storage](telemetry-storage.md)
- [Automotive bench design](automotive-bench-design.md)
- [Debug policy](debug-policy.md)

## Hardware handbook

- [Technical handbook](technical/README.md)
- [Components](technical/components.md)
- [Power budget](technical/power.md)
- [Wiring and interfaces](technical/wiring.md)
- [Pajero IV technical guide](technical/pajero-iv.md)

## Example: local API

The development API is loopback-only. Start it and open the interactive contract:

```sh
docker compose up --build api
open http://localhost:8000/docs
```

Synthetic device telemetry requires the configured device bearer credential:

```sh
curl --fail-with-body \
  -H 'Authorization: Bearer <device-token>' \
  -H 'Idempotency-Key: 018f00b9-9c1f-7b3a-b0ad-7e6a6e4e0001' \
  -H 'Content-Type: application/json' \
  -d '{"vehicle_id":"demo","metrics":[{"metric":"speed","value":0,"unit":"km/h","observed_at":"2026-12-31T16:00:00Z","source":"synthetic","quality":"demo"}],"alerts":[]}' \
  http://127.0.0.1:8000/v1/device/telemetry
```

This example is synthetic. It does not transmit to a vehicle.

## Example: architecture

```mermaid
flowchart LR
 Phone[Mobile dashboard] -->|Local: authenticated BLE| Box[Vehicle controller]
 Phone -->|Remote: HTTPS| API[Backend API]
 API -->|Authenticated device channel| Box
 Box -->|Protected receive-only interface| CAN[Automotive CAN]
 CAN --> Vehicle[OEM vehicle systems]
```

## Visual references

![OpenCarBridge product concept](assets/opencarbridge-concept.png)

*Concept only: dimensions and hardware are proposed, not validated.*

![Pajero GO WILD concept](assets/pajero-iv/Red%20Go%20Wild%20Mountain%20Expedition-1.png)

*Styling concept only: not a validated modification or installation.*
