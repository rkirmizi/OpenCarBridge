# Persistence architecture

Use SQLModel for table mappings, with synchronous sessions initially.
Keep Pydantic API contracts separate from persistence models.
PostgreSQL migrations are authoritative; do not use create_all to provision
the database. The existing SQL migration owns constraints and indexes.
Alembic, psycopg 3, Compose database service, session lifecycle and live
integration tests are follow-up work. No API writes are enabled by this change.

Alembic now owns schema migration for fresh databases; the original SQL is historical reference only.
