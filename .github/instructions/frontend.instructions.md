---
applyTo: "frontend/**/*.ts,frontend/**/*.html,frontend/**/*.css"
---

Frontend changes must:

- use Angular standalone components unless there is a clear reason not to
- centralize REST and WebSocket logic in services
- use Angular Material for baseline UI
- use RxJS intentionally and avoid nested subscriptions
- keep TradingView integration isolated in a reusable component
- avoid embedding backend URLs in templates
- preserve a dashboard-first operator workflow
