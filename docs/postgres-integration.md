# Isolated PostgreSQL integration

Run `docker compose -f compose.postgres.yaml up --build --abort-on-container-exit --exit-code-from integration`.
Clean up with `docker compose -f compose.postgres.yaml down -v` (disposable test data only).

Alembic initializes a fresh test database, exercises downgrade and upgrade before integration tests. No host database
port is published. Credentials are disposable and must not be used in production.
The test checks SQLModel insertion and PostgreSQL JSONB null semantics.
API persistence remains follow-up work.

The required `quality` CI job also runs this isolated PostgreSQL test and
removes its disposable database volume even when the test fails.
