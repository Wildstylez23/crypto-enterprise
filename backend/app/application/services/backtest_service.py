from __future__ import annotations

import asyncio
from datetime import datetime, timezone

from sqlalchemy import desc, select

from app.backtest.freqtrade_execution import FreqtradeBacktestExecution
from app.core.db import async_session_factory
from app.infrastructure.database.models import BacktestRun
from app.realtime.manager import WebSocketManager
from app.schemas.backtests import BacktestCreateRequest
from redis.asyncio import Redis


class BacktestService:
    def __init__(self, ws_manager: WebSocketManager, redis_client: Redis | None = None) -> None:
        self.adapter = FreqtradeBacktestExecution()
        self.ws_manager = ws_manager
        self.redis_client = redis_client

    async def submit(self, payload: BacktestCreateRequest) -> BacktestRun:
        async with async_session_factory() as session:
            run = BacktestRun(
                strategy_name=payload.strategy_name,
                symbol=payload.symbol.upper(),
                timeframe=payload.timeframe,
                status="queued",
                engine="freqtrade-shell",
                start_date=payload.start_date,
                end_date=payload.end_date,
                parameters=payload.parameters,
            )
            session.add(run)
            await session.commit()
            await session.refresh(run)

        await self._publish("queued", run.id, {"strategy_name": run.strategy_name})
        asyncio.create_task(self._execute(run.id))
        return run

    async def list_runs(self) -> list[BacktestRun]:
        async with async_session_factory() as session:
            result = await session.execute(select(BacktestRun).order_by(desc(BacktestRun.created_at)))
            return list(result.scalars().all())

    async def get_run(self, run_id: str) -> BacktestRun | None:
        async with async_session_factory() as session:
            return await session.get(BacktestRun, run_id)

    async def _execute(self, run_id: str) -> None:
        async with async_session_factory() as session:
            run = await session.get(BacktestRun, run_id)
            if run is None:
                return
            run.status = "running"
            run.started_at = datetime.now(timezone.utc)
            await session.commit()

        await self._publish("running", run_id, None)

        async with async_session_factory() as session:
            run = await session.get(BacktestRun, run_id)
            if run is None:
                return
            try:
                timerange = f"{run.start_date.strftime('%Y%m%d')}-{run.end_date.strftime('%Y%m%d')}"
                shell_result = await self.adapter.run_backtest(
                    strategy_name=run.strategy_name,
                    symbol=run.symbol,
                    timeframe=run.timeframe,
                    timerange=timerange,
                )
                run.status = "completed"
                run.result_summary = shell_result.summary
                run.error_message = None
            except Exception as exc:  # pragma: no cover - external process path
                run.status = "failed"
                run.error_message = str(exc)
            finally:
                run.finished_at = datetime.now(timezone.utc)
                await session.commit()
                await session.refresh(run)

        await self._publish(run.status, run.id, run.result_summary)

    async def _publish(self, status: str, run_id: str, summary: dict | None) -> None:
        payload = {"channel": "backtests", "run_id": run_id, "status": status, "summary": summary}
        await self.ws_manager.broadcast_json("backtests", payload)
        if self.redis_client is not None:
            await self.redis_client.publish("backtests", str(payload))
