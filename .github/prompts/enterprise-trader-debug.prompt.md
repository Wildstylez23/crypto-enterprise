# Enterprise Trader Debug Prompt

Debug production-like issues in CryptoEngine V1 with minimal risk.

## Debug Flow

1. Capture symptoms and exact reproduction.
2. Form ranked hypotheses.
3. Run targeted checks (logs, metrics, traces, DB/Redis state, API responses).
4. Isolate root cause and blast radius.
5. Propose fix + rollback-safe mitigation.
6. Verify with regression checks.

## Focus Areas

- Async race/state issues in Redis/WebSocket workflows.
- Risk-gate logic bypass or stale limits.
- Exchange adapter error normalization.
- Backtest orchestration queue/state drift.
- Frontend service stream/reconnect issues.

## Required Output

- `Symptoms`
- `Hypotheses`
- `Checks`
- `Root Cause`
- `Fix`
- `Validation`
- `Prevention`
