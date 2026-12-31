# OpenCarBridge

[English](README.md) | [Türkçe](README.tr.md)

**Adventure is in our nature. Technology is our advantage.**

**Go Wild. Stay Connected.**

![GO WILD expedition — target vehicle appearance](docs/assets/pajero-iv/Red%20Go%20Wild%20Mountain%20Expedition-1.png)

*GO WILD — AI-generated target styling concept, not a validated vehicle modification.*

![OpenCarBridge product concept](docs/assets/opencarbridge-concept.png)

*Concept artwork: hardware, dimensions and features are proposed, not validated.*

Open-source modular connected comfort for existing vehicles.

**Status:** pre-alpha; no validated vehicle compatibility.

> OpenCarBridge is a software and engineering project, not a vehicle control
> certification or an instruction to modify a vehicle. The initial releases are
> synthetic and read-only. Do not connect this project to a vehicle until the
> bench and safety acceptance gates in the [project status](docs/PROJECT_STATUS.md)
> are independently completed.

## Start here

| I want to… | Go to |
|---|---|
| Install and run locally | [Installation guide](INSTALL.md) |
| Use the API | [Backend guide](backend/README.md) |
| Build the dashboard | [Mobile guide](mobile/README.md) |
| Understand firmware | [Firmware guide](firmware/README.md) |
| Browse contracts | [Contract catalog](contracts/README.md) |
| Review vehicle scope | [Supported vehicles](docs/vehicles.md) |
| Track readiness | [Project status](docs/PROJECT_STATUS.md) |
| Read all documentation | [Documentation index](docs/README.md) |

## What works today

- Synthetic, database-backed telemetry and alert contracts.
- Authenticated device ingestion with per-device replay protection.
- Authenticated user telemetry history with per-vehicle authorization.
- Immutable vehicle reference profiles and per-capability evidence.
- Read-only compatibility comparison and hysteretic alert transitions.
- A display-only Flutter dashboard with explicit freshness and unavailable states.
- C++17 host-testable firmware core with a receive-only fake CAN reader.

## What remains gated

Real vehicle operation, offline BLE pairing, Android device validation, persistent
threshold preferences, push notifications, physical CAN capture, power and
watchdog validation, and vehicle-specific compatibility evidence are not complete.
The project does not provide an immobilizer bypass or safety-critical controls.

## Our first reference vehicle: 2015 Mitsubishi Pajero IV

White 3.2 DI-D — planned reference build, not yet verified.

```mermaid
flowchart LR
 P[2015 Pajero IV] --- B[OpenCarBridge control box]
 B --- C[Comfort modules]
 B --- D[Optional connectivity and cameras]
```

Explore the [full Pajero concept](docs/vehicles/pajero-iv.md) or browse [Supported Vehicles](docs/vehicles.md) for other models.

## Explore your vehicle

- [2015 Mitsubishi Pajero IV concept](docs/vehicles/pajero-iv.md)
- [2010 Kia Sorento XM concept](docs/vehicles/sorento-xm.md)

Both are planned, not verified.

## Offline-first, three-tier architecture (proposed)

OpenCarBridge is a monorepo with three independently deployable components.

```mermaid
flowchart LR
 M[Mobile: iOS and Android] <-->|HTTPS - remote| B[Backend API]
 M <-->|Authenticated BLE - local| V[Vehicle controller]
 B <-->|Authenticated encrypted device channel| V[Vehicle controller]
 V --- C[Protected vehicle interfaces]
```

- `vehicle/`: low-power MCU firmware, hardware interfaces, vehicle adapters and optional gateway.
- `backend/`: Python API, device identity, telemetry, alerts and command lifecycle.
- `mobile/`: shared Flutter application for iOS and Android; synthetic display-only dashboard scaffold.
- `contracts/`: versioned telemetry and command schemas shared across components.
- `infra/`: reproducible development and deployment infrastructure.

The existing Python simulator remains in its current location until migration and CI are updated together. MQTT over TLS is a candidate device transport, not a finalized decision.

## Three operating modes

| Mode | Connection | Intended behavior |
|---|---|---|
| Local | Authenticated Bluetooth Low Energy | Read telemetry, configure preferences and request individually validated comfort functions without internet or backend |
| Remote | Internet and backend | Authenticated remote telemetry and supported commands |
| Autonomous | On-device policy and persistent configuration | Selected validated behaviors without a phone or server |

Local operation is a core requirement, not an optional cloud feature. The mobile app prefers an authenticated local session when available and clearly reports connection state. Remote fallback must not silently replay commands. Both transports use versioned semantic commands and the same vehicle-side authorization and safety policy; raw CAN is never exposed.

The controller retains versioned preferences in protected persistent storage, including selected window, mirror, lock and sunroof behavior where supported. Pairing requires explicit owner authorization, encrypted authenticated sessions, replay protection and a local revocation/reset path. BLE signal strength or disconnection alone must never trigger locking or closure. Occupant/key safety, OEM anti-pinch protection, vehicle state and per-capability validation are prerequisites. Unsupported or uncertain functions remain disabled. Offline operation must preserve OEM controls and fail safely.

## Architecture (proposed)
```mermaid
flowchart TD
 UI[Mobile local UI] <-->|BLE| MCU[Low-power MCU: ESP32 candidate]
 Host[Optional Python Linux gateway] --> MCU
 MCU --- Config[Persistent configuration and safety policy]
 MCU --> CAN[Protected CAN interface]
 CAN --> Vehicle[Vehicle: initially listen-only]
 Host --> Plugins[Vehicle adapters and feature plugins]
 Host --> LTE[Optional LTE and GNSS]
```
The MCU handles watchdog, sleep and fail-silent behavior. Python hosts optional services. ESP-IDF is a candidate; compare alternatives and measure power before selecting hardware. Docker is for development and reproducible builds, not MCU runtime.

## Roadmap
| Target | Exit criteria |
|---|---|
| POC v0.1 | Simulator, BLE transport prototype, passive bench CAN capture, power and fault tests |
| MVP v0.2 | Pajero IV read-only telemetry, offline BLE local UI, secure persistent configuration, sleep/wake validation |
| v0.3 Comfort | Individually validated window, mirror and climate modules |
| v0.4 Connectivity | Authenticated LTE/GNSS, scheduling and signed updates |
| v0.5 Expansion | Sorento XM adapter, display, camera and accessory modules |

The live [issue and pull request backlog](https://github.com/rkirmizi/OpenCarBridge)
is the source of truth. The snapshot in [PROJECT_STATUS.md](docs/PROJECT_STATUS.md)
lists only independently verifiable acceptance gates.

## Technical documentation

[Hardware, power budget, wiring and Pajero installation handbook](docs/technical/README.md).

## Development
Docker and Docker Compose v2 are required; no host Python installation is needed. Run from the repository root:

```sh
docker compose build
docker compose run --rm dev ruff check .
docker compose run --rm dev mypy src tests
docker compose run --rm dev
```

The test container runs without network access. CI uses the same commands; the current test command requires 100% combined coverage with branch measurement enabled. Firmware toolchains and hardware-in-loop tests remain planned. Coverage alone does not establish safety. Recommended protection for develop and main: require PRs, at least one approval, the `quality` check, and block direct pushes. Actual enforcement must be verified separately.

## Contribution workflow
Create atomic issues with acceptance criteria. Branch from develop, use Conventional Commits, open PRs targeting develop and require review and passing CI. Releases use develop-to-main PRs and version tags. No direct commits to either permanent branch.

## Safety
Bench first; passive observation before any vehicle actuation. Preserve OEM operation, fail silent, protect against automotive transients and never expose raw CAN remotely. Remote start remains research pending independent safety and legal review. No immobilizer bypass or safety-critical control. Not validated for public-road use.

## License
[GNU GPL v3](LICENSE).

## Supported Vehicles

Initial targets: 2015 Mitsubishi Pajero IV 3.2 DI-D and Kia Sorento XM (variant pending). Both are planned, not verified. See the [compatibility catalog](docs/vehicles.md) or [request vehicle support](https://github.com/rkirmizi/OpenCarBridge/issues/new?template=vehicle-support.yml).

Installation: [INSTALL.md](INSTALL.md).
