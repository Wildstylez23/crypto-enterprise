 Phase Plan — Enterprise Navigation + Core Pages (Dutch-First) for CryptoEngine V1

  ## Summary

  Implement the next phase as a broad platform shell + core feature pages rollout, aligned to your full navigation and control requirements.
  This phase delivers:

  1. Full main navigation and top/global control bar.
  2. New feature-page scaffolds with real backend APIs and explicit empty states.
  3. Backend control endpoints (engine start/stop/noodstop) with audit logging and risk-safe behavior.
  4. Route + navigation RBAC enforcement.
  5. Dutch-primary UI text with English fallback.
  6. Markten via REST snapshot + WS updates, and Nieuws via curated RSS aggregation.

  ## Locked Product Decisions

  - Scope: Navigation + core pages (broad expansion first, not bots-only deep).
  - Data strategy: Real APIs + explicit empty states.
  - Kill switch behavior: Backend-controlled safety actions.
  - Language: Dutch primary + English fallback.
  - RBAC: Route + nav RBAC enforced.
  - Charts stack: ECharts + TradingView embed.
  - Nieuws source: Curated RSS aggregation.
  - Markten feed: REST snapshot + websocket incremental updates.

  ———

  ## 1) Information Architecture and Routes (Frontend)

  ### Main navigation (exact order)

  Overzicht, Bots, Markten, Portemonnees, Orders, AI, Nieuws, Grafieken, Portfolio, Risk & Limits, Alerts, Rapporten, Admin, Instellingen.

  ### Route map

  - / -> Overzicht
  - /bots
  - /markten
  - /portemonnees
  - /orders
  - /ai
  - /nieuws
  - /grafieken
  - /portfolio
  - /risk-limits
  - /alerts
  - /rapporten
  - /admin
  - /instellingen

  ### Top/global controls (always visible in shell)

  - Exchange scope filter
  - Search (bot/symbol/event)
  - Date range (van, tot)
  - Currency toggle (USD/EUR)
  - Shortcut button (Ctrl+K)
  - Bot aanmaken, Melding aanmaken, Exports
  - Noodstop / AI Kill Switch
  - Engine controls: Vernieuwen, Engine starten, Engine stoppen

  ———

  ## 2) Frontend Architecture Changes

  ## Folder additions

  - frontend/src/app/core/api/
    engine-api.service.ts, markets-api.service.ts, wallets-api.service.ts, news-api.service.ts, portfolio-api.service.ts, risk-api.service.ts, alerts-
    api.service.ts, reports-api.service.ts, admin-api.service.ts
  - frontend/src/app/core/websocket/
    markets-ws.service.ts, events-ws.service.ts
  - frontend/src/app/core/auth/
    roles.ts, authz.service.ts
  - frontend/src/app/core/guards/
    role.guard.ts
  - frontend/src/app/core/i18n/
    translations.nl.ts, translations.en.ts, i18n.service.ts
  - frontend/src/app/features/...
    new standalone page components for all listed routes.
  - frontend/src/app/shared/
    table-grid/, widgets/, charts/ primitives reused across pages.

  ## Shell behavior

  - Keep existing terminal visual style.
  - Replace current limited nav with full menu and section grouping.
  - Wire top controls to centralized state service (ShellStateService).
  - Route-aware breadcrumbs.
  - Bottom status bar retains engine/latency/exchange health.

  ## RBAC enforcement

  Roles:

  - admin, trader, risk_officer, investor, auditor.

  Access map:

  - Admin-only: /admin, /instellingen (sensitive settings subsections), kill-switch action.
  - Trader: /bots, /orders, /markten, /grafieken.
  - Risk officer: /risk-limits, /alerts, /rapporten.
  - Investor: /overzicht, /portfolio, /nieuws, /grafieken (read-only).
  - Auditor: /rapporten, /alerts, /orders (read-only).

  Use both:

  - route guard (canActivate)
  - nav item visibility filter
  - deny screen for unauthorized deep links.

  ## i18n strategy

  - All UI labels keyed via t('...').
  - Dutch strings complete in this phase.
  - English fallback file complete for all new keys.
  - No mixed hardcoded bilingual labels in templates.

  ———

  ## 3) Backend API Additions and Changes

  ## Existing APIs retained

  Keep existing bots, orders, trades, signals, system routes operational.

  ## New control endpoints (global/top controls)

  Under /api/v1/system:

  - POST /engine/start
  - POST /engine/stop
  - POST /engine/refresh
  - POST /engine/kill-switch
  - POST /engine/ai-kill-switch
  - GET /engine/status

  All control actions:

  - write audit log row
  - publish control event to Redis + WS
  - require role (admin for kill switch, trader/admin for start/stop/refresh)

  ## Markten endpoints

  - GET /api/v1/markets/snapshot?exchange=&symbol=&limit=
  - GET /api/v1/markets/movers?window=24h&limit=
  - WS /ws/markets -> incremental market updates

  Payload fields:
  exchange, symbol, price, pct_24h, volume_24h, source, updated_at.

  ## Portemonnees endpoints

  - POST /api/v1/wallets/demo
  - POST /api/v1/wallets/exchange-connect
  - GET /api/v1/wallets
  - PATCH /api/v1/wallets/{id}
  - POST /api/v1/wallets/{id}/reset
  - DELETE /api/v1/wallets/{id}
  - POST /api/v1/wallets/reset-demo-all
  - GET /api/v1/wallets/{id}/positions
  - GET /api/v1/wallets/exchange-links

  ## AI page endpoints

  - POST /api/v1/ai/agent/ask
  - POST /api/v1/ai/agent/action-plan
  - GET /api/v1/ai/recommendations
  - POST /api/v1/ai/automode/run
  - GET /api/v1/ai/smart-detection
  - GET /api/v1/ai/js-events
  - PATCH /api/v1/bots/{id}/ai-config

  ## Nieuws endpoints (RSS aggregation)

  - GET /api/v1/news?source=&from=&to=&limit=
  - POST /api/v1/news/refresh (admin/trader only)

  Backend scheduler job:

  - pull configured RSS feeds
  - normalize title/url/source/published_at/tags
  - deduplicate by canonical URL hash
  - cache latest list in Redis + persist minimal metadata in PostgreSQL.

  ## Grafieken endpoints

  - GET /api/v1/charts/candles?...
  - GET /api/v1/charts/analysis?...
  - GET /api/v1/charts/opportunities?...
  - GET /api/v1/charts/recommended-settings?...

  ## Portfolio endpoints

  - GET /api/v1/portfolio/value
  - GET /api/v1/portfolio/fx
  - GET /api/v1/portfolio/coverage
  - GET /api/v1/portfolio/breakdown

  ## Risk/Alerts/Reports/Admin endpoints

  - Risk:
      - GET /api/v1/risk/limits
      - PATCH /api/v1/risk/limits
      - GET /api/v1/risk/exposure
  - Alerts:
      - POST /api/v1/alerts
      - GET /api/v1/alerts
      - PATCH /api/v1/alerts/{id}
      - DELETE /api/v1/alerts/{id}
  - Reports:
      - GET /api/v1/reports
      - POST /api/v1/reports/export
  - Admin:
      - GET /api/v1/admin/users
      - GET /api/v1/admin/api-keys
      - GET /api/v1/admin/exchange-accounts
      - GET /api/v1/admin/system-health
      - GET /api/v1/admin/logs

  ———

  ## 4) Data Model and Persistence Additions

  Add tables (Alembic migrations):

  - wallets
  - wallet_positions
  - exchange_wallet_links
  - market_snapshots
  - market_movers
  - news_items
  - engine_control_events
  - alerts
  - report_exports
  - audit_logs (if missing, otherwise extend)

  Indexing:

  - news_items(published_at desc, source)
  - market_snapshots(exchange, symbol, updated_at desc)
  - alerts(status, severity, created_at desc)
  - engine_control_events(created_at desc, actor_role)

  ———

  ## 5) Page-by-Page Delivery Content (This Phase)

  ## Overzicht

  - KPI widgets, engine status, recent events, recent alerts, quick links.

  ## Bots

  - Existing table/actions retained.
  - Add required filters and expanded form sections (strategy/risk/AI config fields).
  - Add live monitor and trace sections with initial API wiring + explicit empty states.

  ## Markten

  - Real-time table + strongest movers panel.

  ## Portemonnees

  - Demo wallet creation + exchange connect form + wallet actions + positions + links section.

  ## Orders

  - Existing orders page integrated with global filters and role-based actions.

  ## AI

  - Agent form + automode controls + smart detection list + js-events log + per-coin profile cards.

  ## Nieuws

  - Article feed with source/time filters and refresh button.

  ## Grafieken

  - Symbol/pair selector, controls/presets/range shortcuts/replay controls, chart panels (TradingView + ECharts overlays).

  ## Portfolio

  - Value/conversion cards, FX cards, coverage cards, breakdown table.

  ## Risk & Limits / Alerts / Rapporten / Admin / Instellingen

  - Functional scaffolds connected to real APIs.
  - Explicit empty states for not-yet-populated datasets.

  ———

  ## 6) Testing and Acceptance Criteria

  ## Frontend tests

  - Route guard tests for each role against each route.
  - Shell top-controls state tests.
  - Bots form validation tests.
  - Markten table live update tests.
  - Portemonnee create/connect flow tests.
  - Nieuws list/filter tests.
  - Grafieken control interaction tests.
  - i18n fallback tests (nl primary, en fallback).

  ## Backend tests

  - Engine control endpoints: authz + audit log + Redis event emission.
  - Markets snapshot + websocket payload contract tests.
  - Wallet CRUD/positions/connect validation tests.
  - News ingestion dedup + sorting tests.
  - Alerts CRUD and report export request tests.
  - RBAC authorization matrix tests for sensitive endpoints.

  ## Integration scenarios

  1. Trader starts engine, creates alert, sees market updates.
  2. Admin activates kill switch, event appears in UI monitor and audit log.
  3. Risk officer updates limits and sees reflected risk cards.


  ## 7) Rollout Plan

  1. Backend endpoints + migrations (feature flags enabled, UI hidden).
  2. Frontend route/nav rollout with guards and empty states.
  3. Enable page-by-page data wiring (Markten, Portemonnees, Nieuws, Portfolio first).
  4. Enable control actions (start/stop/kill) with audit dashboards.
  5. Final hardening, docs, and production config checks.

  ———

  ## 8) Assumptions and Defaults

  - Auth remains current baseline; RBAC enforcement in this phase is frontend + backend hook based on available auth context.
  - Missing live exchange/news credentials use safe empty-state behavior, not fake production data.
  - No live-trading bypass: control actions remain risk-gated and audited.
  - Freqtrade backtest engine remains untouched in this phase except navigation/API integration points.