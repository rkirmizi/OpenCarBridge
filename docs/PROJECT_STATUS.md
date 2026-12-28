# OpenCarBridge — project handoff

Updated: 2026-12-28. Verify current develop, PRs and CI before resuming; this is a snapshot, not live status.

## Implemented through PR #51 (merged)
- Python 3.12 / FastAPI, SQLModel, PostgreSQL, psycopg and Alembic.
- Synthetic read-only CAN simulator, versioned telemetry/alert contracts, device authentication and vehicle assignment.
- Transactional synthetic telemetry ingestion; success only after commit; missing database or SQLAlchemy failure returns 503.
- Docker development and isolated PostgreSQL integration, root and component INSTALL/Makefiles, environment example, opt-in development diagnostics.
- C++17 portable firmware core and fake reader tests. No physical vehicle validation yet.

## PR #52 (pending verification and merge)
Shared SQLAlchemy engine per API process via FastAPI lifespan, separate sessions/transactions, disposal at shutdown. Initial quality failure was a stale string argument in a storage test; correction submitted on the same branch. Recheck all required CI before merging.

## Resume here
1. Verify #52 merged and both quality and firmware-host checks passed; fix failures without weakening gates.
2. Review stale database configuration documentation and add reproducible local PostgreSQL setup/migration workflow if needed.
3. Continue #19: replay protection, authenticated user/vehicle authorization, bounded telemetry history, TLS transport design and tests. Do not close until acceptance criteria are met.
4. Continue mobile offline BLE (#30, #20), vehicle profiles (#26), telemetry (#18), and isolated hardware bench (#8, #21, #3, #4). Physical measurements and hardware selection remain pending.

## Working agreements
- Feature branches from develop; PRs to develop use squash and required CI (Ruff, strict mypy, 100% branch coverage, PostgreSQL integration, firmware host tests). Main uses merge commits.
- Enable per-PR auto-merge where supported; connector has repeatedly failed to enable it, so manual merge may be needed.
- Link issues and close only verified completed acceptance criteria. Update this handoff at session end.
- Target first 2015 Pajero IV 3.2 DI-D, then Sorento XM. Offline-first BLE and autonomous local policy, backend optional for local operation.
- Synthetic/read-only until independent bench and vehicle-specific validation; no live actuation, immobilizer bypass or safety-critical control. Never commit credentials or personal data.
