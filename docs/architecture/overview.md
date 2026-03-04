# Architecture Overview

CryptoEngine V1 is a monorepo with three primary concerns:

1. **Backend** — FastAPI orchestration, AI signal services, exchange adapters, risk checks, and Freqtrade backtest orchestration
2. **Frontend** — Angular SPA for dashboarding, backtests, trades, TradingView charts, and operator controls
3. **Infrastructure** — Docker, ECS task definitions, NGINX, and monitoring scaffolds

## Runtime shape

- PostgreSQL = durable system of record
- Redis = cache + pub/sub + ephemeral event fan-out
- FastAPI = REST + WebSocket boundary
- Angular = operator console
- Freqtrade = backtesting subsystem

## Extension points

Institutional modules are intentionally isolated under infrastructure/application boundaries so they can evolve independently.
