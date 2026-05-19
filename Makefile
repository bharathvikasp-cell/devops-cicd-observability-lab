.PHONY: install test dev compose-up compose-down smoke

install:
	python3 -m pip install -r requirements.txt

test:
	pytest

dev:
	uvicorn app.main:app --reload --port 8000

compose-up:
	docker compose up --build

compose-down:
	docker compose down

smoke:
	python3 scripts/smoke_test.py http://localhost:8000
