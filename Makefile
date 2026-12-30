.PHONY: install run debug test clean lint lint-strict

UV			= uv run
MYPY_FLAGS = --warn-return-any --warn-unused-ignores \
             --ignore-missing-imports --disallow-untyped-defs \
             --check-untyped-defs

install:
	uv sync --locked
run:
	$(UV) python3 -m src
debug:
	$(UV) python3 -m pdb -m src
test:
	$(UV) python3 -m pytest -v ./tests
clean:
	find . -name '*cache*' -type d -exec rm -rf {} +

flake:
	$(UV) flake8 .

lint: flake
	$(UV) mypy . $(MYPY_FLAGS)

lint-strict: flake
	$(UV) mypy . --strict
