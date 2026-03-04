from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import desc, select

from app.core.db import async_session_factory
from app.infrastructure.database.models import Trade


class TradeService:
    async def list_trades(self, limit: int = 25) -> list[Trade]:
        async with async_session_factory() as session:
            result = await session.execute(select(Trade).order_by(desc(Trade.created_at)).limit(limit))
            trades = list(result.scalars().all())

            if trades:
                return trades

            demo_trade = Trade(
                symbol="BTC/USDT",
                side="buy",
                quantity=0.05,
                price=64000.0,
                source="demo",
                metadata_json={"mode": "demo"},
                created_at=datetime.now(timezone.utc),
            )
            session.add(demo_trade)
            await session.commit()
            await session.refresh(demo_trade)
            return [demo_trade]

    async def get_by_order_id(self, order_id: str) -> Trade | None:
        async with async_session_factory() as session:
            result = await session.execute(
                select(Trade).where(Trade.order_id == order_id).order_by(desc(Trade.created_at)).limit(1)
            )
            return result.scalars().first()

    async def record_signal_trade(
        self,
        symbol: str,
        side: str,
        price: float,
        source: str,
        metadata_json: dict,
        order_id: str | None = None,
        bot_id: str | None = None,
        execution_mode: str | None = None,
        exchange_name: str | None = None,
    ) -> Trade:
        async with async_session_factory() as session:
            trade = Trade(
                symbol=symbol,
                side=side,
                quantity=metadata_json.get("quantity", 0.01),
                price=price,
                source=source,
                metadata_json=metadata_json,
                order_id=order_id,
                bot_id=bot_id,
                execution_mode=execution_mode,
                exchange_name=exchange_name,
                created_at=datetime.now(timezone.utc),
            )
            session.add(trade)
            await session.commit()
            await session.refresh(trade)
            return trade
