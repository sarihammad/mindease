.PHONY: setup train test run-rasa run-actions sanity lint format compose-up compose-down all

setup:
	python -m venv .venv && . .venv/bin/activate && pip install -r actions/requirements.txt && pip install -r rasa/requirements.txt

train:
	RASA_TELEMETRY_ENABLED=false rasa train --domain rasa/domain.yml --config rasa/config.yml --data rasa/data

test:
	rasa test --stories rasa/data/test_stories.yml --nlu rasa/data/nlu.yml --out ./.rasa/tests

run-rasa:
	rasa run --enable-api --endpoints rasa/endpoints.yml --credentials rasa/credentials.yml --port $(RASA_PORT) --cors "*"

run-actions:
	uvicorn actions.app.main:app --host 0.0.0.0 --port $(ACTIONS_PORT) --reload

sanity:
	python scripts/seed_demo_conversations.py

lint:
	ruff check . && black --check .

format:
	ruff check . --fix && black .

compose-up:
	docker compose -f docker/docker-compose.yml up -d --build

compose-down:
	docker compose -f docker/docker-compose.yml down

all: make setup train test
