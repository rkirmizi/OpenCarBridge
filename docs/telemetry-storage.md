# PostgreSQL telemetry storage

The initial migration defines an append-only reading table. JSONB preserves numbers,
booleans, strings and JSON null; SQL NULL is not accepted for the value column.
Observation and receipt timestamps are separate. Device and vehicle identifiers
must come from authenticated, authorized ingestion, not arbitrary client claims.

Apply on an empty development PostgreSQL database with:
```sh
OCB_DATABASE_URL="$DATABASE_URL" alembic upgrade head
```

History queries filter by the authenticated user's authorized vehicle and metric,
order by observed_at and id descending, and use a 100-row maximum keyset page.
All query values are bound parameters. The index supports that query shape. No
public database port is required.

Telemetry ingestion persists only after commit. Each request must include a UUID
`Idempotency-Key`; the database enforces uniqueness per device and returns HTTP
409 for repeated keys, including concurrent requests. Existing rows receive
generated keys during migration. User identity credentials and per-vehicle
allowlists are configured with hashed tokens in the API environment. Production
account provisioning and token lifecycle management remain pending. Do not
deploy the local Compose service to production. Alembic is
authoritative for fresh databases; the original SQL is historical reference
only. Existing manually initialized databases require schema verification
before any Alembic stamp.
