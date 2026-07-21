.PHONY: setup test lint format compile ci freeze validate-release

setup:
	python -m pip install --upgrade pip
	python -m pip install -e ".[dev]"

test:
	pytest -q

lint:
	ruff check .

format:
	ruff format .
	ruff check . --fix

compile:
	python -m compileall -q src

ci: lint test compile

freeze:
	python scripts/freeze_dependencies.py --output requirements-lock-macos.txt

validate-release:
	python scripts/validate_release.py
