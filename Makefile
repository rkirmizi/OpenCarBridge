.PHONY: setup dev test health down
setup:
	$(MAKE) -C backend setup
dev: setup
	$(MAKE) -C backend dev
test:
	$(MAKE) -C backend test
	$(MAKE) -C firmware test
health:
	$(MAKE) -C backend health
down:
	$(MAKE) -C backend down
