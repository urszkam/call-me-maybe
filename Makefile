MYPY_FLAGS	= --warn-return-any --warn-unused-ignores
			  --ignore-missing-imports --disallow-untyped-defs
			  --check-untyped-defs

install:

run:
	uv run python -m src
debug:

clean:

flake:
	flake8 .

lint: flake
	mypy . $(MYPY_FLAGS)

lint-strict: flake
	mypy . --strict