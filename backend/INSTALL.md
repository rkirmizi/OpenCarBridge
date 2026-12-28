# Backend installation

Install Docker with Compose v2, Make and curl. From this directory run `make setup`, `make dev`, `make health`, `make test`, `make integration`, and `make down`. Health should report ok and synthetic mode. Integration uses disposable PostgreSQL and Alembic and deletes test volumes. No production data or deployment.
