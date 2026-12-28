COMPOSE = docker compose --project-directory .. -f ../compose.yaml
POSTGRES = docker compose --project-directory .. -f ../compose.postgres.yaml
.PHONY: setup dev test health down integration
setup:
	$(COMPOSE) build
dev:
	$(COMPOSE) up -d api
test:
	$(COMPOSE) run --rm dev ruff check .
	$(COMPOSE) run --rm dev mypy src tests
	$(COMPOSE) run --rm dev
health:
	curl -fsS http://127.0.0.1:8000/health
down:
	$(COMPOSE) down
integration:
	@status=0; $(POSTGRES) up --build --abort-on-container-exit --exit-code-from integration || status=$$?; $(POSTGRES) down -v || exit 1; exit $$status
