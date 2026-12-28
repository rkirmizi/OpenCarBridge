# PostgreSQL telemetry storage (proposed)

The first migration defines an append-only reading table. JSONB preserves numbers,
booleans, strings and JSON null; SQL NULL is not accepted for the value column.
Observation and receipt timestamps are separate. Device and vehicle identifiers
must come from authenticated, authorized ingestion, not arbitrary client claims.

Apply on an empty development PostgreSQL database with:
```sh
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f db/migrations/001_telemetry.sql
```

History queries must filter by authorized vehicle and metric, order by observed_at
and id descending, and use bounded keyset pagination. Parameterize all inputs.
The index supports that query shape. No public database port is required.

This migration is a foundation only: API persistence, database roles, migration
tracking, retention, replay protection and PostgreSQL integration tests remain
pending. Existing synthetic API behavior is unchanged. Do not deploy to production.
