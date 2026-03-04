# Repository-wide instructions for GitHub Copilot

Read `AGENTS.md` first.

Key expectations:

- Keep a strict backend/frontend/infra separation.
- Freqtrade is the official backtest engine for V1. Wrap it; do not replace it.
- TradingView payloads are external signal input, never direct authorization to trade.
- Keep FastAPI routes thin and move business logic into services.
- Keep Angular components presentational where possible and centralize API/WebSocket logic in services.
- Add types, tests, and environment-driven configuration.
- Never commit secrets, tokens, or exchange credentials.
- Preserve paper-safe defaults and risk boundaries.
- For institutional extensions (prime broker, FIX, compliance, AML/KYC, proof-of-reserves, anomaly detection, MEV), prefer isolated adapters and feature flags.
