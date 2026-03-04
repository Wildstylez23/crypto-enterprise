# Enterprise Trader Prompt Dispatcher (Compatibility Entry)

Use this file as the stable entrypoint. Route work to one specialized prompt file before execution.

## 1. Load Required Guidance

1. Read nearest `AGENTS.md`.
2. Read `.github/copilot-instructions.md`.
3. Read matching `.github/instructions/*.instructions.md`.

## 2. Select Prompt by Intent

- Backend implementation -> `enterprise-trader-implement-backend.prompt.md`
- Frontend implementation -> `enterprise-trader-implement-frontend.prompt.md`
- Code review -> `enterprise-trader-review.prompt.md`
- Debugging/incident -> `enterprise-trader-debug.prompt.md`
- Planning/specification -> `enterprise-trader-plan.prompt.md`
- Runbook execution -> `enterprise-trader-runbook.prompt.md`

## 3. Apply Non-Negotiables

- Keep secrets env-driven.
- Route trading actions through risk/compliance gates.
- Keep Freqtrade as V1 backtest engine.
- Keep API handlers thin and service-oriented.
- Keep Redis/WebSocket flows async and auditable.

## 4. Input Envelope

Use the standard envelope defined in `README.md`.
