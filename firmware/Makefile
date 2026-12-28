CXX ?= c++
.PHONY: setup test
setup:
	$(CXX) --version
test:
	@set -e; bin=$$(mktemp); trap 'rm -f "$$bin"' EXIT; $(CXX) -std=c++17 -Wall -Wextra -Werror -Iinclude tests/core_test.cpp -o "$$bin"; "$$bin"
