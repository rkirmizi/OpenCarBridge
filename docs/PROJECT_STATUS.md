# OpenCarBridge — project handoff

Updated: 2026-12-31. Verify current develop, PRs and CI before resuming; this is a snapshot, not live status.

## Implemented through PR #51 (merged)
- Python 3.12 / FastAPI, SQLModel, PostgreSQL, psycopg and Alembic.
- Synthetic read-only CAN simulator, versioned telemetry/alert contracts, device authentication and vehicle assignment.
- Transactional synthetic telemetry ingestion; success only after commit; missing database or SQLAlchemy failure returns 503.
- Docker development and isolated PostgreSQL integration, root and component INSTALL/Makefiles, environment example, opt-in development diagnostics.
- C++17 portable firmware core and fake reader tests. No physical vehicle validation yet.

## PRs #52–#53 (merged)
Shared SQLAlchemy engine per API process via FastAPI lifespan, separate sessions/transactions, and disposal at shutdown. Merged to develop on 2026-12-28.
Per-device telemetry idempotency keys and atomic duplicate rejection. PR #53 merged on 2026-12-31.

## Resume here
1. Keep database configuration and migration instructions aligned; isolated PostgreSQL Compose is for integration tests only, and the API needs a user-supplied `OCB_DATABASE_URL`.
2. Verify and merge the current backend authorization/history/TLS branch for #19. User provisioning and token lifecycle remain operational follow-ups; the API stays a synthetic-only prototype.
3. Continue mobile offline BLE (#30, #20), vehicle profiles (#26), telemetry (#18), and isolated hardware bench (#8, #21, #3, #4). Physical measurements and hardware selection remain pending.

## Working agreements
- Feature branches from develop; PRs to develop use squash and required CI (Ruff, strict mypy, 100% branch coverage, PostgreSQL integration, firmware host tests). Main uses merge commits.
- Enable per-PR auto-merge where supported; connector has repeatedly failed to enable it, so manual merge may be needed.
- Link issues and close only verified completed acceptance criteria. Update this handoff at session end.
- Target first 2015 Pajero IV 3.2 DI-D, then Sorento XM. Offline-first BLE and autonomous local policy, backend optional for local operation.
- Synthetic/read-only until independent bench and vehicle-specific validation; no live actuation, immobilizer bypass or safety-critical control. Never commit credentials or personal data.
