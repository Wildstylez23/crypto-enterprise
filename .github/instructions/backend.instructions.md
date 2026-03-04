---
applyTo: "backend/**/*.py"
---

Backend changes must:

- preserve FastAPI + async SQLAlchemy + Redis patterns
- keep route handlers thin
- keep exchange adapters out of routers
- route all execution intents through risk and compliance services
- treat Freqtrade as the backtest authority
- use structured logging
- fail safely when infrastructure dependencies are unavailable
- prefer mockable adapters over direct vendor coupling
