# Backend Agent Rules

Read the root `AGENTS.md` first.

Backend-specific expectations:

- Keep FastAPI routers thin.
- Put business logic in `application/services/`.
- Keep adapters in `infrastructure/`.
- Keep AI inference in `ai/`.
- Treat Freqtrade orchestration as a shell integration, not a reimplementation.
- TradingView alerts become validated signal events before they can become trade intents.
- Risk and compliance checks must stay explicit.
- Favor async I/O and typed schemas.
