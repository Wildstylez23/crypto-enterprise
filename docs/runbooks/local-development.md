# Local Development Runbook

## Start the stack

```bash
cp .env.example .env
docker compose up --build
```

## Backend checks

- Health: `GET /health`
- Ready: `GET /ready`
- OpenAPI: `GET /docs`
- Metrics: `GET /metrics`

## Frontend checks

- Open `http://localhost:4200`
- Dashboard should load live module status
- Backtests page should be able to submit a demo job
- TradingView chart should render

## Notes

- The scaffold can run with fake backtests enabled.
- Infrastructure startup is optional in development so the API can boot even when Postgres/Redis are not yet reachable.
