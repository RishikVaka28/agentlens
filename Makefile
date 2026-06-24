.PHONY: install test lint dev docker-up example

install:
	python3 -m venv .venv
	. .venv/bin/activate && pip install -r requirements-dev.txt

test:
	. .venv/bin/activate && pytest

lint:
	. .venv/bin/activate && ruff check .

dev:
	. .venv/bin/activate && uvicorn agentlens.main:app --reload

docker-up:
	docker compose up --build

example:
	. .venv/bin/activate && python3 examples/send_trace.py
