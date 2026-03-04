# CryptoEngine V1 Implementation Checklist

Use this checklist while implementing or reviewing changes.

## 1. Placement and Boundaries
- Keep business logic in services (`application/`), not route handlers.
- Keep adapters in infrastructure/exchange boundaries.
- Keep AI inference isolated from API and DB session creation.
- Keep frontend business logic out of shared presentational components.

## 2. Trading and Risk Safety
- Gate all order flows through risk policy checks.
- Keep kill-switch and exposure constraints explicit and testable.
- Avoid any direct execution path that bypasses validation.
- Keep paper-safe defaults when requirements are ambiguous.

## 3. Backtest Policy (Freqtrade)
- Treat Freqtrade as the authoritative V1 backtest engine.
- Store request payloads and normalized result metrics.
- Avoid synchronous long-running backtests in request handlers.
- Queue jobs and emit status events through Redis/WebSocket flow.

## 4. Data, Async, and Observability
- Use async SQLAlchemy sessions for PostgreSQL I/O paths.
- Use async Redis client for cache/pub-sub/ephemeral state.
- Keep PostgreSQL as durable source of truth.
- Log critical actions with structured and traceable events.

## 5. Security and Config
- Keep secrets environment-driven; never hardcode credentials.
- Keep CORS, auth, and rate-limit behavior explicit in config.
- Validate external inputs with typed schemas.
- Avoid leaking raw stack traces or secrets to API clients.

## 6. Definition of Done
- Keep code in the correct architectural layer.
- Add or update meaningful backend/frontend tests.
- Update docs when behavior or operations change.
- Keep Docker/dev/ECS workflow conceptually intact.
