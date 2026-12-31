# Backend installation

Install Docker with Compose v2, Make and curl. From this directory run `make setup`, `make dev`, `make health`, `make test`, `make integration`, and `make down`. Health should report ok and synthetic mode. Integration uses disposable PostgreSQL and Alembic and deletes test volumes. No production data or deployment.

Development diagnostics configuration: `OCB_ENV=development OCB_DEBUG=1 make dev`. Defaults are production and 0. Recreate the API with `make down` first if changing configuration. This enables a configuration flag only; no diagnostic endpoint exists yet.

## Environment variables

From the repository root run `cp -n .env.example .env` (or `make setup`) and edit `.env`. Backend Make commands explicitly load the root file; shell environment values take precedence. Compose passes only named variables to the API.

| Variable | Purpose |
|---|---|
| OCB_ENV | production (default) or development |
| OCB_DEBUG | 0 (default) or 1, development only |
| OCB_DEVICE_ID | Local device identity; blank disables authentication |
| OCB_DEVICE_TOKEN_SHA256 | SHA-256 hex digest of a privately generated device token; blank disables authentication |
| OCB_DEVICE_VEHICLE_ID | Authorized vehicle; blank denies ingestion |
| OCB_DATABASE_URL | PostgreSQL URL used by the API and manual Alembic migrations |
| OCB_TEST_DATABASE_URL | Set by isolated integration Compose only; never use production data |

Restart/recreate the API after edits. Keep tokens and connection credentials private. Integration credentials are disposable and independent of API configuration.

Telemetry ingestion requires OCB_DATABASE_URL pointing to a migrated PostgreSQL database. Without it, ingestion returns 503. Supply a UUID `Idempotency-Key` header for each telemetry event; a repeated key from the same device is rejected with HTTP 409, including concurrent duplicates. Success is reported only after commit. The demo endpoint remains synthetic.

The API creates one database engine per process at startup and disposes it on shutdown. Each write uses its own session and transaction. Restart the API after changing the database URL.
