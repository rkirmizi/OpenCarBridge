# OpenCarBridge — project handoff

Updated: 2026-12-31. Verify current develop, PRs and CI before resuming; this is a snapshot, not live status.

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

## Current gaps
- Issue #19 has the synthetic-only API foundation; production user provisioning and token lifecycle remain operational follow-ups.
- Software-only work adds immutable versioned vehicle profile/evidence storage, authenticated read-only profile comparison and capability catalog, threshold transition logic, and a synthetic Flutter dashboard.
- Profile ingestion/approval, persisted threshold preferences, push notifications, authenticated offline BLE pairing/revocation, and real telemetry transports remain unimplemented.
- Flutter widget tests and an iOS no-codesign build pass locally on Flutter 3.50.1. Android build is blocked by the unaccepted NDK license; no SDK terms are accepted automatically. Physical bench capture, power measurements, watchdog validation, and vehicle compatibility require isolated hardware. Do not close #3, #4, #8, #21, #20 or #30 until their full acceptance criteria are independently verified.

## Working agreements
- Feature branches from develop; PRs to develop use squash and required CI (Ruff, strict mypy, 100% branch coverage, PostgreSQL integration, firmware host tests). Main uses merge commits.
- Enable per-PR auto-merge where supported; connector has repeatedly failed to enable it, so manual merge may be needed.
- Link issues and close only verified completed acceptance criteria. Update this handoff at session end.
- Target first 2015 Pajero IV 3.2 DI-D, then Sorento XM. Offline-first BLE and autonomous local policy, backend optional for local operation.
- Synthetic/read-only until independent bench and vehicle-specific validation; no live actuation, immobilizer bypass or safety-critical control. Never commit credentials or personal data.
