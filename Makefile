SHELL := /bin/bash

up:
	docker compose up --build

down:
	docker compose down --remove-orphans

logs:
	docker compose logs -f backend frontend

logs-worker:
	docker compose --profile worker logs -f worker

backend-dev:
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

worker-dev:
	cd backend && python -m app.workers.bot_signal_worker

frontend-dev:
	cd frontend && npm install && npm run start

test-backend:
	cd backend && pytest

migrate:
	cd backend && alembic upgrade head

freqtrade-init:
	mkdir -p freqtrade/user_data/strategies
	docker compose run --rm freqtrade create-userdir --userdir user_data || true

freqtrade-backtest:
	./scripts/run_freqtrade_backtest.sh
