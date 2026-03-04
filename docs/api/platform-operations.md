# Platform Operations API (Dutch Operator Surface)

This document describes the additional V1 operator-facing APIs added for the enterprise dashboard surface.

## Engine Controls

- `GET /api/v1/engine/status`
- `POST /api/v1/engine/start`
- `POST /api/v1/engine/stop`
- `POST /api/v1/engine/refresh`
- `POST /api/v1/engine/kill-switch`
- `POST /api/v1/engine/ai-kill-switch`
- `POST /api/v1/engine/reset-kill-switch`

Request body for control actions:

```json
{ "actor_role": "operator" }
```

## Market and News

- `GET /api/v1/markets?exchange=binance&limit=100`
- `GET /api/v1/markets/movers?exchange=binance&limit=5`
- `GET /api/v1/news?limit=30`
- `POST /api/v1/news/refresh?limit=30`
- `GET /ws/markets`

Market data defaults to synthetic feed when `ALLOW_LIVE_MARKET_FETCH=false`.

## Wallets and Portfolio

- `POST /api/v1/wallets/demo`
- `POST /api/v1/wallets/connect`
- `GET /api/v1/wallets`
- `PATCH /api/v1/wallets/{wallet_id}`
- `POST /api/v1/wallets/{wallet_id}/reset`
- `DELETE /api/v1/wallets/{wallet_id}`
- `POST /api/v1/wallets/demo/reset-all`
- `GET /api/v1/wallets/positions`

Portfolio endpoints:

- `GET /api/v1/portfolio/value`
- `GET /api/v1/portfolio/fx`
- `GET /api/v1/portfolio/coverage`
- `GET /api/v1/portfolio/breakdown`

## Risk, Alerts, Reports, Admin, Charts

Risk:

- `GET /api/v1/risk/limits`
- `PUT /api/v1/risk/limits`
- `GET /api/v1/risk/exposure`

Alerts:

- `POST /api/v1/alerts`
- `GET /api/v1/alerts`
- `PATCH /api/v1/alerts/{alert_id}`
- `DELETE /api/v1/alerts/{alert_id}`

Reports:

- `GET /api/v1/reports`
- `POST /api/v1/reports/export`

Admin:

- `GET /api/v1/admin/users`
- `GET /api/v1/admin/api-keys`
- `GET /api/v1/admin/exchange-accounts`
- `GET /api/v1/admin/system-health`
- `GET /api/v1/admin/logs`

Charts:

- `POST /api/v1/charts/candles`
- `GET /api/v1/charts/analysis`
- `GET /api/v1/charts/opportunities`
- `GET /api/v1/charts/recommended-settings`

## Environment Variables

Added settings:

- `ALLOW_LIVE_MARKET_FETCH`
- `MARKET_WATCHLIST`
- `NEWS_RSS_URLS`
