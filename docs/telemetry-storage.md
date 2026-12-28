# PostgreSQL telemetry storage (proposed)

The first migration defines an append-only reading table. JSONB preserves numbers,
booleans, strings and JSON null; SQL NULL is not accepted for the value column.
Observation and receipt timestamps are separate. Device and vehicle identifiers
must come from authenticated, authorized ingestion, not arbitrary client claims.

Apply on an empty development PostgreSQL database with:
```sh
OCB_DATABASE_URL="$DATABASE_URL" alembic upgrade head
```

History queries must filter by authorized vehicle and metric, order by observed_at
and id descending, and use bounded keyset pagination. Parameterize all inputs.
The index supports that query shape. No public database port is required.

This migration is a foundation only: API persistence, database roles, retention and replay protection remain
pending. Existing synthetic API behavior is unchanged. Do not deploy to production. Alembic is authoritative for fresh databases; the original SQL is historical reference only. Existing manually initialized databases require schema verification before any Alembic stamp.
