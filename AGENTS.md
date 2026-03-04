# AGENTS.md — CryptoEngine V1 "Enterprise Trader"

## Purpose

This repository contains **CryptoEngine V1**, an enterprise-grade crypto trading platform with:

- **Python 3.11** backend
- **PyTorch** AI modules
- **Freqtrade** as the **backtest engine**
- **FastAPI** API layer
- **PostgreSQL** for durable storage
- **Redis** for cache, pub/sub, queues, and rate limiting
- **Angular + Angular Material** frontend
- **Docker** for local and CI environments
- **AWS ECS** deployment target

This file tells coding agents how to work in this repo.

---

## Mission

Build a production-structured monorepo for a crypto trading platform that supports:

- research and strategy development
- backtesting via Freqtrade
- AI-assisted signal generation with PyTorch
- exchange connectivity
- live and paper trading orchestration
- real-time dashboards
- auditability and operational safety

Agents must optimize for:

1. **correctness**
2. **maintainability**
3. **risk controls**
4. **observability**
5. **clear module boundaries**

---

## Non-Negotiable Rules

1. **Never hardcode secrets.**
   - Use environment variables.
   - Keep `.env.example` updated.
   - Never commit API keys, private keys, passwords, or tokens.

2. **Separate concerns clearly.**
   - AI logic must not be mixed into HTTP route handlers.
   - Exchange integration must not be embedded directly in UI code.
   - Business logic belongs in services, not controllers.

3. **All trading actions must be risk-gated.**
   - Any order path must pass through a risk policy layer.
   - Backtests may simulate execution, but live/paper trade code must not bypass validation.

4. **Freqtrade is the backtest engine.**
   - Do not reimplement a second backtest engine unless explicitly required.
   - Wrap or integrate Freqtrade instead of duplicating core capabilities.

5. **Use async where appropriate.**
   - FastAPI endpoints should be async when calling I/O.
   - Redis, PostgreSQL, and websocket layers should be async.

6. **Keep the project runnable.**
   - Every change must preserve local Docker-based startup where practical.
   - Avoid introducing tools that are incompatible with ECS unless required.

7. **Favor minimal production-grade implementations.**
   - No toy placeholders if a small real implementation is feasible.
   - Stubs are acceptable only when clearly isolated and named.

8. **Preserve auditability.**
   - Critical actions must be logged.
   - Trade events, backtests, model runs, and config changes should be traceable.

---

## Product Scope

### In Scope

- strategy configuration
- Freqtrade backtesting orchestration
- PyTorch signal service / model inference
- exchange adapters via `ccxt` or exchange-specific wrappers
- FastAPI REST and WebSocket APIs
- Angular SPA dashboard
- PostgreSQL persistence
- Redis cache / pub-sub / live events
- Docker Compose for local development
- ECS-compatible container deployment

### Out of Scope for V1 Unless Explicitly Requested

- custom matching engines
- HFT kernel-bypass networking
- proprietary exchange custody systems
- regulated fund administration workflows
- full on-chain settlement stack
- multi-region consensus coordination

---

## Required Monorepo Layout

Agents should prefer this structure unless a strong reason exists to change it:

```text
.
├── AGENTS.md
├── README.md
├── .env.example
├── docker-compose.yml
├── Makefile
├── infra/
│   ├── ecs/
│   ├── nginx/
│   ├── terraform/                # optional, if added keep modular
│   └── monitoring/
├── backend/
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── alembic/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/
│   │   ├── api/
│   │   ├── domain/
│   │   ├── application/
│   │   ├── infrastructure/
│   │   ├── ai/
│   │   ├── exchange/
│   │   ├── backtest/
│   │   ├── realtime/
│   │   ├── risk/
│   │   └── tests/
│   └── scripts/
├── frontend/
│   ├── package.json
│   ├── angular.json
│   └── src/
│       ├── app/
│       │   ├── core/
│       │   ├── features/
│       │   ├── shared/
│       │   └── services/
│       └── environments/
└── docs/
    ├── architecture/
    ├── api/
    ├── runbooks/
    └── decisions/
```

---

## Architecture Principles

### Backend Layers

Use a clean, pragmatic layered architecture:

- `domain/`: entities, value objects, domain policies
- `application/`: use cases, orchestration, service interfaces
- `infrastructure/`: db, redis, external APIs, adapters
- `api/`: FastAPI routers, request/response schemas, websocket endpoints

### Module Responsibilities

#### `app/ai/`
Contains:
- model loading
- inference services
- feature transformations
- training metadata integration
- prediction DTOs

Do not place route logic or direct DB session creation here.

#### `app/exchange/`
Contains:
- exchange base interface
- ccxt wrappers
- exchange account abstractions
- order placement / cancel / status services
- retry and backoff policies

All live or paper execution flows should be isolated here or in `application/` orchestration.

#### `app/backtest/`
Contains:
- Freqtrade integration layer
- strategy serialization helpers
- backtest job execution and result parsing
- backtest result persistence
- parameter sweep orchestration if implemented

Backtests must be treated as jobs, not blocking API calls, unless the implementation is intentionally local/dev-only.

#### `app/realtime/`
Contains:
- websocket connection manager
- pub/sub consumers
- stream fan-out to clients
- live trade / bot / signal broadcasting

#### `app/risk/`
Contains:
- position limits
- notional exposure checks
- drawdown rules
- kill switch logic
- order validation policies

---

## Freqtrade Backtest Engine Policy

Freqtrade is the authoritative backtesting subsystem for V1.

### Required Guidance

1. Prefer integration through a **thin orchestration layer**.
2. Keep strategy source generation deterministic.
3. Persist backtest inputs and outputs:
   - strategy name
   - symbol / pair universe
   - timeframe
   - date range
   - parameter set
   - metrics
   - artifact paths
4. Parse and normalize result data into backend models.
5. Avoid long-running backtests inside synchronous HTTP request lifecycles.
6. Prefer background execution via worker or task queue.

### Minimum V1 Backtest Flow

1. API receives backtest request.
2. Request validated and stored.
3. Job queued.
4. Freqtrade execution adapter runs backtest.
5. Results parsed and written to PostgreSQL.
6. Summary event published to Redis.
7. Frontend receives status updates via WebSocket.

### Do Not

- embed Freqtrade CLI calls directly inside route handlers
- store only raw output without normalized metrics
- mix live trading logic with backtest-only code paths

---

## Backend Standards

### Python

- Target **Python 3.11**.
- Use type hints broadly.
- Prefer `pydantic` for I/O schemas and settings.
- Use `SQLAlchemy` async engine/session for PostgreSQL.
- Use a Redis async client.
- Keep functions small and side effects explicit.

### FastAPI

- Use an app factory if practical.
- Version routes under `/api/v1`.
- Include `/health` and `/ready` endpoints.
- Use dependency injection for DB sessions, auth, settings, and services.
- Validate request/response models explicitly.

### Database

- PostgreSQL is the source of truth.
- Use Alembic for migrations.
- Every table should include timestamps where appropriate.
- Add indexes to frequently queried fields.
- Favor normalized schema for core transactional records.

Suggested core tables:
- users
- roles
- exchange_accounts
- bots
- strategies
- backtest_runs
- backtest_metrics
- trades
- orders
- positions
- signals
- audit_logs

### Redis

Use Redis for:
- caching hot dashboard data
- websocket pub/sub fan-out
- ephemeral job state
- rate limiting
- short-lived locks where needed

Do not use Redis as the sole durable store for trade or backtest history.

### Logging and Observability

- Prefer structured logging.
- Include correlation/request IDs where available.
- Log order lifecycle events.
- Log backtest start/end/failure.
- Log model inference failures with enough context for debugging.

### Error Handling

- Centralize exception handling.
- Return clear API error shapes.
- Do not leak secrets or raw stack traces to clients.

---

## AI / PyTorch Standards

PyTorch support is for **signal generation, feature scoring, or model-assisted decision support**.

### Requirements

- Separate model definition, loading, and inference.
- Keep model artifacts out of git unless intentionally tiny.
- Model paths must be configurable.
- Add a version field for model metadata.
- Expose deterministic inference interfaces where possible.

### Minimum AI Service Contract

The AI layer should be able to:
- load a configured model
- accept feature input
- produce score / signal output
- return confidence metadata if available
- fail gracefully when model artifacts are unavailable

### Recommended Structure

```text
backend/app/ai/
├── models/
├── features/
├── services/
├── schemas/
└── registry/
```

Do not couple PyTorch tensor code to API route definitions.

---

## Exchange Integration Standards

- Prefer adapter interfaces.
- Use `ccxt` where appropriate.
- Keep exchange-specific quirks isolated.
- Implement retry/backoff around network calls.
- Normalize order states internally.
- Never scatter raw exchange payload assumptions across the codebase.

### Minimum Exchange Abstraction

Each exchange adapter should support:
- health check / connectivity
- account balance fetch
- market metadata fetch
- ticker / candles fetch
- order placement
- order cancel
- order status fetch

---

## Frontend Standards

### Angular

Use Angular as an SPA with clear feature boundaries.

Preferred structure:

```text
frontend/src/app/
├── core/
│   ├── auth/
│   ├── interceptors/
│   ├── guards/
│   └── layout/
├── features/
│   ├── dashboard/
│   ├── backtests/
│   ├── bots/
│   ├── trades/
│   └── settings/
├── shared/
│   ├── components/
│   ├── pipes/
│   └── models/
└── services/
    ├── api/
    ├── websocket/
    └── state/
```

### UI Rules

- Use Angular Material for baseline components.
- Use reactive forms.
- Keep feature logic out of shared UI components.
- Centralize API calls in services.
- Use RxJS intentionally; avoid unnecessary nested subscriptions.

### Real-Time Updates

Frontend must support live updates for:
- backtest job status
- bot status
- trade events
- AI signals

Use websocket services with reconnection logic and RxJS streams.

---

## API Design Guidance

### Minimum REST Endpoints

Provide or preserve routes similar to:

- `GET /health`
- `GET /ready`
- `GET /api/v1/health`
- `POST /api/v1/backtests`
- `GET /api/v1/backtests/{id}`
- `GET /api/v1/backtests`
- `GET /api/v1/strategies`
- `POST /api/v1/bots`
- `GET /api/v1/trades`

### WebSocket Endpoints

Prefer endpoints such as:

- `/ws/backtests`
- `/ws/trades`
- `/ws/signals`

---

## Security Baseline

Agents must preserve or improve the following:

- JWT-based auth if auth is present
- password hashing via secure library
- CORS policy explicit, never wildcard in production config
- rate limiting for sensitive endpoints
- input validation on all external payloads
- environment-driven secrets
- no secrets in logs

If a change introduces auth, use a clean and minimal implementation with clear boundaries.

---

## Docker and ECS Guidance

### Docker

- Use multi-stage builds where practical.
- Keep image size reasonable.
- Do not bake secrets into images.
- Ensure backend and frontend can be built independently.

### Docker Compose

Local development should be able to run:
- backend
- frontend
- postgres
- redis
- optional worker

### ECS

When adding ECS artifacts:
- keep task definitions environment-driven
- separate service concerns cleanly
- expose health checks
- assume stateless app containers where possible

---

## Testing Policy

### Minimum Expectations

Every meaningful backend change should include one or more of:
- unit tests
- integration tests
- schema validation tests
- endpoint tests

Frontend changes should include, where appropriate:
- component tests
- service tests
- guard/interceptor tests

### Backtest and Trading Safety

- Do not write tests that place real exchange orders.
- Exchange tests must use mocks, fixtures, or sandbox layers.
- Backtest tests should validate result parsing and orchestration.

---

## Coding Style

### Python

- Follow PEP 8.
- Use descriptive names.
- Avoid giant files.
- Prefer dependency injection over hidden globals.
- Keep route handlers thin.

### TypeScript

- Use strict typing where reasonable.
- Keep interfaces/models near feature boundaries or shared models.
- Avoid business logic in templates.

### Naming

- Use explicit names like `BacktestRunService`, `ExchangeAdapter`, `RiskPolicy`, `WebSocketManager`.
- Avoid vague names like `Helper`, `Utils`, `Manager2`, `DataThing`.

---

## Agent Workflow

When implementing changes, agents should follow this sequence:

1. Understand the requested feature.
2. Locate the correct architectural layer.
3. Modify the smallest coherent set of files.
4. Keep interfaces stable when possible.
5. Add or update tests.
6. Update docs or README when behavior changes.
7. Verify local commands still make sense.

### When Scaffolding New Features

Agents should prefer to generate:
- directory tree
- config files
- minimal production-style implementations
- typed schemas
- service interfaces
- health checks
- test skeletons

---

## Definition of Done

A task is not done unless most of the following are true:

- code is placed in the correct layer
- no secrets are introduced
- config is environment-driven
- models and schemas are typed
- migrations exist for schema changes
- tests or test scaffolding exist
- endpoints are documented or discoverable
- docker/dev workflow is not broken conceptually
- logging and error handling are reasonable

---

## Preferred Build / Run Commands

Agents should preserve or introduce commands similar to these where relevant:

```bash
# backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# frontend
cd frontend
npm install
ng serve --host 0.0.0.0 --port 4200

# local stack
docker compose up --build

# database migrations
cd backend
alembic upgrade head

# tests
pytest
```

If new tooling is added, update README and associated config.

---

## Preferred Initial Deliverables for New Repository Generation

If the repo is being bootstrapped from scratch, agents should prioritize this order:

1. monorepo structure
2. backend app skeleton
3. database + redis wiring
4. Freqtrade backtest integration shell
5. AI inference service shell
6. Angular dashboard shell
7. Docker Compose
8. ECS deployment examples
9. tests and docs

---

## Documentation Policy

Whenever adding a major subsystem, add at least one document under `docs/` for:
- architecture overview
- operational notes
- assumptions or limitations

Good docs matter for:
- backtest workflows
- exchange configuration
- model loading
- deployment steps
- failure modes

---

## Safe Defaults When Requirements Are Ambiguous

If requirements are unclear, agents should default to:

- paper-trading-safe behavior over live execution
- background jobs over blocking requests
- normalized DB schema over ad hoc JSON blobs
- modular adapters over direct vendor coupling
- websocket broadcasting through Redis pub/sub
- minimal clean UI over ornate UI

---

## Explicit Anti-Patterns

Do not introduce these unless explicitly requested:

- direct DB queries inside Angular code
- raw exchange calls inside FastAPI routers
- monolithic `main.py` files containing all logic
- duplicate configuration sources
- backtest execution blocking user-facing request threads
- training code mixed into inference-only services
- silent exception swallowing
- hardcoded ports/hosts scattered across code
- secret values committed into repo

---

## Final Instruction for Agents

When asked to generate or modify this system:

- produce **production-structured code**
- keep implementations **minimal but real**
- prefer **clarity over cleverness**
- preserve **risk boundaries**
- treat **Freqtrade as the official backtesting engine** for V1
- make the result easy for another engineer to extend



---

## Institutional Extension Modules (Scaffold Policy)

The following subsystems are included as **shells / extension points** in this repository and must remain isolated until explicitly productized:

- prime broker integration
- FIX protocol gateway
- real-time compliance monitoring
- AML / KYC screening pipeline
- on-chain proof-of-reserves snapshots
- AI-driven risk anomaly detection
- cross-chain MEV extraction module

Guidance:

1. Keep these modules behind service boundaries.
2. Do not mix institutional extension code into V1 backtest flows.
3. Any module that can trigger orders, transfers, or custody operations must be:
   - config-gated
   - audited
   - disabled by default
4. If an extension requires third-party connectivity, provide a mockable adapter first.
5. Preserve a paper-safe local development mode at all times.

---

## AI Coding Agent Integration

This repository is intentionally prepared for multiple coding agents.

### Supported Guidance Files

- root `AGENTS.md` for repository-wide constraints
- nearest `AGENTS.md` files inside `backend/` and `frontend/`
- `.github/copilot-instructions.md` for GitHub Copilot repository instructions
- `.github/instructions/*.instructions.md` for path-specific Copilot guidance
- `.github/prompts/*.prompt.md` for reusable task prompts
- `.github/agents/*.agent.md` for specialized Copilot coding-agent personas

### Agent Behavior Expectations

Agents operating in this repo should:

1. read the nearest `AGENTS.md` before making edits
2. respect path-specific instructions
3. avoid cross-layer leakage
4. keep changes minimal and coherent
5. prefer safe defaults over speculative live-trading logic
6. treat TradingView alerts as external signals, not automatic execution authority
7. preserve the Freqtrade boundary as the official backtest engine for V1

### Special Rule for Generated Code

If code is generated by Copilot, Codex, or any other agent:
- keep TODO markers explicit
- avoid fake implementations that masquerade as complete production logic
- document assumptions in README or docs when behavior is partial
