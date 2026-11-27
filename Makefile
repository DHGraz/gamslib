# make test, coverage, documentation, etc
SHELL := /bin/bash

.PHONY: all test coverage clean docs build test-all

docs:
	@zensical serve

test:
	@uv run pytest tests 

# Run all tests with different python versions
test-versions:
	@uv run --python 3.11 --isolated --with-editable '.[test]' pytest
	@uv run --python 3.12 --isolated --with-editable '.[test]' pytest
	@uv run --python 3.13 --isolated --with-editable '.[test]' pytest
	@uv run --python 3.14 --isolated --with-editable '.[test]' pytest
	@uv run --python 3.15 --isolated --with-editable '.[test]' pytest

lint:
	@uv run ruff check src  
		@uv run ruff format --check src

coverage:
	@uv run pytest tests --cov-report term-missing --cov=gamslib 

build:
	@uv build	
