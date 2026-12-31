# Development

[Project home](../README.md) | [Türkçe ana sayfa](../README.tr.md)

Install Docker and Compose v2. Run `docker compose build` and `docker compose run --rm dev`. CI also runs Ruff and mypy. This simulator supports synthetic standard classic CAN frames only; no hardware or transmit interface. Transitive dependency locking and image digest pinning remain follow-up work.

## Common workflow

```sh
cp -n .env.example .env
docker compose build
docker compose run --rm dev ruff check .
docker compose run --rm dev mypy src tests
docker compose run --rm dev pytest
docker compose up --build api
```

Use the component Makefiles for shorter commands:

```sh
make setup
make test
make health
make down
```

The test container is network-isolated. Integration PostgreSQL is disposable
and must not use production credentials or private vehicle captures.
