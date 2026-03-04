---
name: cryptoengine-v1-enterprise-trader
description: Repository operating playbook for CryptoEngine V1 Enterprise Trader. Use when implementing, reviewing, or refactoring code in this repo across FastAPI backend, Freqtrade backtesting, PyTorch signal services, exchange adapters, risk controls, Redis/WebSocket realtime flows, Angular frontend, Docker/ECS deployment, and related tests/docs.
---

# CryptoEngine V1 Enterprise Trader

Apply these steps to keep changes production-structured, risk-gated, and auditable.

## Run Workflow
1. Read root [AGENTS.md](../../AGENTS.md) before editing any file.
2. Read nearest path-specific guidance when working in:
- [backend/AGENTS.md](../../backend/AGENTS.md)
- [frontend/AGENTS.md](../../frontend/AGENTS.md)
3. Place code in the correct layer:
- `domain/`: entities, value objects, domain policies
- `application/`: use cases, orchestration, service interfaces
- `infrastructure/`: database/redis/external adapters
- `api/`: HTTP and WebSocket boundary only
4. Keep API handlers thin and push business logic into services.
5. Add or update tests for meaningful behavior changes.
6. Update docs when behavior, operational flow, or interfaces change.
7. Verify local run/test commands still make sense after edits.

## Enforce Non-Negotiables
- Keep secrets out of code and logs; use environment-driven config.
- Pass all order-creating flows through explicit risk policy checks.
- Treat Freqtrade as the only backtest engine for V1; integrate, do not reimplement.
- Use async I/O for FastAPI + PostgreSQL + Redis + WebSocket paths.
- Preserve auditability with structured logs for critical events.

## Apply Backend Boundaries
- Keep AI tensor/model logic in `backend/app/ai/`.
- Keep exchange adapters and vendor quirks in `backend/app/exchange/`.
- Keep backtest orchestration/parsing in `backend/app/backtest/`.
- Keep WebSocket/pub-sub fan-out in `backend/app/realtime/`.
- Keep limit/validation/kill-switch logic in `backend/app/risk/`.
- Keep Freqtrade execution out of route handlers; run as job-oriented orchestration.

## Apply Frontend Boundaries
- Use Angular Material as baseline component system.
- Keep API/WebSocket access in services, not components/templates.
- Use reactive forms and typed models where practical.
- Keep environment-driven API host configuration; avoid hardcoded backend URLs.
- Keep feature logic in feature modules and shared UI components presentation-focused.

## Apply Trading and Backtest Safety
1. Validate and persist backtest requests before execution.
2. Queue long-running backtests instead of blocking request/response cycles.
3. Persist normalized backtest inputs/outputs (not raw-only dumps).
4. Publish status events via Redis and expose updates over WebSocket.
5. Treat TradingView/external alerts as signals that still require policy validation.
6. Keep local development paper-safe by default.

## Prompt Pack Integration
- Use the modular prompt pack at [../../.github/prompts/README.md](../../.github/prompts/README.md).
- Start from [../../.github/prompts/enterprise-trader.prompt.md](../../.github/prompts/enterprise-trader.prompt.md) when intent is not yet specific.
- Route to specialized prompt files for backend/frontend/review/debug/plan/runbook flows.

## Use This Reference
- For implementation checklists and done criteria, read [references/implementation-checklist.md](./references/implementation-checklist.md).
