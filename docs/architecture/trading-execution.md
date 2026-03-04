# Trading Execution Architecture (V1)

## Scope

This subsystem introduces V1 order execution with paper-safe defaults and config-gated live trading.

## Components

- `OrderService`: validates risk/compliance, persists orders/events, executes through adapter, records trades.
- `BotService`: manages bot lifecycle and configuration.
- `SignalService`: normalizes TradingView/AI signals into Redis Streams.
- `BotWorkerService`: consumes Redis Streams and dispatches bot orders.
- `PaperExecutionAdapter`: deterministic immediate fills for `market`, `limit`, `stop`.
- `CcxtExecutionAdapter`: live execution path when enabled and credentials are configured.

## Data Model

- `orders`: durable order lifecycle state.
- `order_events`: immutable lifecycle/audit events.
- `bots`: configuration + run state.
- `trades`: now linked to `order_id` and `bot_id`.

## Runtime Modes

- Default mode: paper execution (`execution_mode=paper`).
- Live mode: enabled only if `LIVE_EXECUTION_ENABLED=true` and credentials exist in `EXCHANGE_CREDENTIALS_JSON`.

## Queueing

- Redis Streams key: `REDIS_SIGNAL_STREAM_KEY`.
- Consumer group: `REDIS_SIGNAL_GROUP`.
- In-API worker can be enabled with `IN_API_BOT_WORKER_ENABLED=true`.
- Standalone worker is available via `python -m app.workers.bot_signal_worker`.
