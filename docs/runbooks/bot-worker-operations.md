# Bot Worker Operations Runbook

## Start worker

Local process:

```bash
cd backend
python -m app.workers.bot_signal_worker
```

Docker profile:

```bash
docker compose --profile worker up --build worker
```

## Required environment

- `REDIS_DSN`
- `REDIS_SIGNAL_STREAM_KEY`
- `REDIS_SIGNAL_GROUP`
- `IN_API_BOT_WORKER_ENABLED`

## Health checks

- API `/health` should show `redis=true`.
- Worker logs should show steady stream reads or idle polling.
- `/api/v1/bots` should show bot status updates (`running` / `error`).

## Common failures

1. `Redis is required for bot worker`:
set `REDIS_DSN` correctly and ensure Redis is reachable.
2. `Live execution is disabled by configuration`:
set `LIVE_EXECUTION_ENABLED=true` only for controlled environments.
3. `Missing credentials for exchange`:
add exchange credentials in `EXCHANGE_CREDENTIALS_JSON`.

## Recovery

1. Stop worker.
2. Fix configuration.
3. Start worker.
4. Re-run signal ingestion endpoint and verify orders/trades events.
