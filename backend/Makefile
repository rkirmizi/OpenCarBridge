COMPOSE = docker compose --env-file ../.env --project-directory .. -f ../compose.yaml
POSTGRES = docker compose --project-directory .. -f ../compose.postgres.yaml
.PHONY: setup env dev test health down integration
env:
	@test -e ../.env || (umask 077; cp -n ../.env.example ../.env)
setup: env
	$(COMPOSE) build
dev: env
	$(COMPOSE) up -d api
test: env
	$(COMPOSE) run --rm dev ruff check .
	$(COMPOSE) run --rm dev mypy src tests
	$(COMPOSE) run --rm dev
health:
	curl -fsS http://127.0.0.1:8000/health
down: env
	$(COMPOSE) down
integration:
	@status=0; $(POSTGRES) up --build --abort-on-container-exit --exit-code-from integration || status=$$?; $(POSTGRES) down -v || exit 1; exit $$status
