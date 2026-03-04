from __future__ import annotations

from sqlalchemy import func, select

from app.core.db import async_session_factory
from app.infrastructure.database.models import Trade


class NavService:
    async def snapshot(self) -> dict:
        async with async_session_factory() as session:
            count_result = await session.execute(select(func.count()).select_from(Trade))
            trade_count = int(count_result.scalar_one())
            pnl_result = await session.execute(select(func.coalesce(func.sum((Trade.price * Trade.quantity)), 0.0)))
            gross_turnover = float(pnl_result.scalar_one())

        return {
            "nav": round(1_000_000 + gross_turnover * 0.01, 2),
            "aum": 1_000_000.0,
            "realized_pnl": round(gross_turnover * 0.002, 2),
            "unrealized_pnl": round(gross_turnover * 0.001, 2),
            "open_positions": trade_count,
            "notes": [
                "NAV is scaffolded from demo trade turnover until portfolio accounting is wired.",
            ],
        }
