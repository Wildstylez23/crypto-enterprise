from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.models.backtests import BacktestRun
from app.services.freqtrade_runner import FreqtradeRunner
from app.services.insights_service import compute_insights


async def run_backtest_job(ctx, run_id: str) -> dict:
    rid = uuid.UUID(run_id)
    runner = FreqtradeRunner()

    async with AsyncSessionLocal() as db:
        run = (await db.execute(select(BacktestRun).where(BacktestRun.id == rid))).scalar_one_or_none()
        if run is None:
            return {"ok": False, "error": "BacktestRun not found"}

        await db.execute(
            update(BacktestRun).where(BacktestRun.id == rid).values(status="running", started_at=datetime.now(timezone.utc))
        )
        await db.commit()

        bt = runner.run_backtest(timerange=run.timerange, config=run.config or {})
        status = "success" if bt.ok else "failed"

        await db.execute(
            update(BacktestRun)
            .where(BacktestRun.id == rid)
            .values(
                status=status,
                finished_at=datetime.now(timezone.utc),
                result=bt.result,
                logs=bt.logs,
            )
        )
        await db.commit()

        return {"ok": bt.ok, "status": status}


async def compute_insights_job(ctx, workspace_id: str) -> dict:
    wid = uuid.UUID(workspace_id)
    async with AsyncSessionLocal() as db:
        count = await compute_insights(db, wid)
        return {"ok": True, "count": count}
