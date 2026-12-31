# Backend installation

Install Docker with Compose v2, Make and curl. From this directory run `make setup`, `make dev`, `make health`, `make test`, `make integration`, and `make down`. Health should report ok and synthetic mode. Integration uses disposable PostgreSQL and Alembic and deletes test volumes. No production data or deployment.

Development diagnostics configuration: `OCB_ENV=development OCB_DEBUG=1 make dev`. Defaults are production and 0. Recreate the API with `make down` first if changing configuration. This enables a configuration flag only; no diagnostic endpoint exists yet.

## Environment variables

From the repository root run `cp -n .env.example .env` (or `make setup`) and edit `.env`. Backend Make commands explicitly load the root file; shell environment values take precedence. Compose passes only named variables to the API.

| Variable | Purpose |
|---|---|
| OCB_ENV | development (local Compose default) or production |
| OCB_DEBUG | 0 (default) or 1, development only |
| OCB_DEVICE_ID | Local device identity; blank disables authentication |
| OCB_DEVICE_TOKEN_SHA256 | SHA-256 hex digest of a privately generated device token; blank disables authentication |
| OCB_DEVICE_VEHICLE_ID | Authorized vehicle; blank denies ingestion |
| OCB_USER_CREDENTIALS_JSON | JSON list of user IDs, SHA-256 token hashes, and authorized vehicle IDs |
| OCB_ADMIN_CREDENTIALS_JSON | JSON list of admin IDs and SHA-256 token hashes for profile review |
| OCB_DATABASE_URL | PostgreSQL URL used by the API and manual Alembic migrations |
| OCB_TEST_DATABASE_URL | Set by isolated integration Compose only; never use production data |
| OCB_TLS_CERTFILE | Production TLS certificate path inside the container |
| OCB_TLS_KEYFILE | Production TLS private-key path inside the container |
| OCB_TLS_DIR | Host directory mounted read-only for TLS files; defaults to `./tls` |

Restart/recreate the API after edits. Keep tokens, connection credentials, certificates, and private keys private. Integration credentials are disposable and independent of API configuration.

Telemetry ingestion requires OCB_DATABASE_URL pointing to a migrated PostgreSQL database. Without it, ingestion returns 503. Supply a UUID `Idempotency-Key` header for each telemetry event; a repeated key from the same device is rejected with HTTP 409, including concurrent duplicates. Success is reported only after commit. The demo endpoint remains synthetic.

User credentials are configured as a JSON array, for example `[{"user_id":"owner-1","token_sha256":"<64 lowercase hex characters>","vehicle_ids":["demo"]}]`. Generate a random high-entropy bearer token and configure only its SHA-256 digest; keep the plaintext token with the client. A user can read telemetry only for listed vehicle IDs. Configuration changes require an API restart.

`GET /v1/user/vehicles/{vehicle_id}/telemetry?metric=...` returns at most 100 records; pass the returned `next_cursor` as `cursor` to continue. Users must be authenticated and authorized for that vehicle.

The local Compose service defaults to development HTTP and binds only to host loopback. The supported production launcher (`python -m opencarbridge.server`) refuses to start without both TLS certificate and private-key files. Mount them under `OCB_TLS_DIR` and set `OCB_TLS_CERTFILE` and `OCB_TLS_KEYFILE` to their container paths. The API does not trust forwarded-protocol headers.

The API creates one database engine per process at startup and disposes it on shutdown. Each write uses its own session and transaction. This is a pre-alpha configuration-backed identity prototype, not a production identity provider or account-provisioning system.
