# OpenCarBridge — project handoff

Updated: 2026-12-31. Verify current develop, open PRs and CI before resuming; this is a readiness snapshot, not live status.

## Readiness summary

| Area | Readiness |
|---|---|
| Backend identity, replay protection and synthetic telemetry | Software foundation implemented |
| Vehicle profiles, compatibility comparison and evidence | Software foundation implemented |
| Persisted threshold policies and hysteretic evaluation | Software foundation implemented |
| Profile submission and review workflow | Software foundation implemented |
| Synthetic Flutter dashboard and local transport policy | Software foundation implemented |
| Real push notification delivery | Not implemented |
| Offline BLE pairing, revocation and device transport | Not implemented |
| Android APK build validation | Blocked by unaccepted NDK license |
| Physical CAN, MCU power, watchdog and vehicle validation | Not started or not documented |
| Public-road vehicle actuation | Not eligible |

## Implemented through PR #51 (merged)
- Python 3.12 / FastAPI, SQLModel, PostgreSQL, psycopg and Alembic.
- Synthetic read-only CAN simulator, versioned telemetry/alert contracts, device authentication and vehicle assignment.
- Transactional synthetic telemetry ingestion; success only after commit; missing database or SQLAlchemy failure returns 503.
- Docker development and isolated PostgreSQL integration, root and component INSTALL/Makefiles, environment example, opt-in development diagnostics.
- C++17 portable firmware core and fake reader tests. No physical vehicle validation yet.

## PRs #52–#54 (merged)
Shared SQLAlchemy engine per API process via FastAPI lifespan, separate sessions/transactions, and disposal at shutdown. Merged to develop on 2026-12-28.
Per-device telemetry idempotency keys and atomic duplicate rejection. PR #53 merged on 2026-12-31.
Fail-closed user authentication, per-vehicle authorization, HTTPS enforcement, keyset telemetry history, and a server entrypoint. PR #54 merged on 2026-12-31.

## PR #55 (merged)
PostgreSQL reference variants and immutable revisions, vehicle instances, capability evidence, authenticated compatibility comparison and a capability catalog. A hysteretic threshold evaluator and synthetic-only Flutter dashboard foundation were also added. PR #55 was merged on 2026-12-31.

## Current gaps
- Persisted threshold preferences and profile review/submission state are implemented as authenticated software foundations. Real push notification delivery remains provider-dependent.
- Authenticated offline BLE pairing/revocation and real local telemetry transport remain unimplemented.
- Flutter widget tests and an iOS no-codesign build pass locally on Flutter 3.50.1. Android build is blocked by the unaccepted NDK license; no SDK terms are accepted automatically. Physical bench capture, power measurements, watchdog validation, and vehicle compatibility require isolated hardware. Do not close #3, #4, #8, #21, #20 or #30 until their full acceptance criteria are independently verified.

## Remaining issue mapping

| Issue | Remaining scope |
|---|---|
| [#18](https://github.com/rkirmizi/OpenCarBridge/issues/18) | Real push delivery, provider configuration and real per-variant telemetry |
| [#20](https://github.com/rkirmizi/OpenCarBridge/issues/20) | Android license acceptance, device/simulator build and transport integration |
| [#26](https://github.com/rkirmizi/OpenCarBridge/issues/26) | Profile publication from approved submissions and independently validated evidence |
| [#30](https://github.com/rkirmizi/OpenCarBridge/issues/30) | Authenticated BLE transport, revocation, pairing UI and offline device validation |
| [#3](https://github.com/rkirmizi/OpenCarBridge/issues/3), [#8](https://github.com/rkirmizi/OpenCarBridge/issues/8), [#21](https://github.com/rkirmizi/OpenCarBridge/issues/21) | Bench hardware, power, watchdog, fault and passive capture validation |
| [#4](https://github.com/rkirmizi/OpenCarBridge/issues/4) | Validated Pajero adapter, local UI and vehicle-specific read-only telemetry |

## Working agreements
- Feature branches from develop; PRs to develop use squash and required CI (Ruff, strict mypy, 100% branch coverage, PostgreSQL integration, firmware host tests). Main uses merge commits.
- Enable per-PR auto-merge where supported; connector has repeatedly failed to enable it, so manual merge may be needed.
- Link issues and close only verified completed acceptance criteria. Update this handoff at session end.
- Target first 2015 Pajero IV 3.2 DI-D, then Sorento XM. Offline-first BLE and autonomous local policy, backend optional for local operation.
- Synthetic/read-only until independent bench and vehicle-specific validation; no live actuation, immobilizer bypass or safety-critical control. Never commit credentials or personal data.
