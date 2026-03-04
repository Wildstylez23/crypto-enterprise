from __future__ import annotations

from datetime import datetime, timezone
from random import Random

from app.core.config import get_settings
from app.infrastructure.exchange.ccxt_adapter import ExchangeAdapter


class MarketService:
    def __init__(self) -> None:
        self.settings = get_settings()

    async def snapshot(self, exchange: str | None = None, limit: int = 100) -> list[dict]:
        exchange_name = (exchange or "binance").lower()
        symbols = self.settings.market_watchlist_list[: max(1, min(limit, 200))]
        rows: list[dict] = []

        for symbol in symbols:
            ticker = await self._fetch_ticker(exchange_name, symbol)
            rows.append(
                {
                    "exchange": exchange_name,
                    "symbol": symbol,
                    "price": round(float(ticker["last"]), 6),
                    "pct_24h": round(float(ticker["percentage"]), 4),
                    "volume_24h": round(float(ticker["baseVolume"]), 6),
                    "source": ticker["source"],
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                }
            )
        return rows

    async def movers(self, exchange: str | None = None, limit: int = 5) -> list[dict]:
        rows = await self.snapshot(exchange=exchange, limit=80)
        ranked = sorted(rows, key=lambda item: abs(item["pct_24h"]), reverse=True)
        return ranked[: max(1, min(limit, 20))]

    async def _fetch_ticker(self, exchange_name: str, symbol: str) -> dict:
        if self.settings.allow_live_market_fetch:
            try:
                adapter = ExchangeAdapter(exchange_name=exchange_name)
                ticker = await adapter.fetch_ticker(symbol)
                return {
                    "last": ticker.get("last") or ticker.get("close") or 0.0,
                    "percentage": ticker.get("percentage") or 0.0,
                    "baseVolume": ticker.get("baseVolume") or 0.0,
                    "source": "ccxt",
                }
            except Exception:
                pass

        seed = f"{exchange_name}:{symbol}:{datetime.now(timezone.utc).strftime('%Y-%m-%d-%H')}"
        rng = Random(seed)
        price = rng.uniform(0.5, 90000)
        pct = rng.uniform(-12, 12)
        volume = rng.uniform(100, 150000)
        return {
            "last": price,
            "percentage": pct,
            "baseVolume": volume,
            "source": "synthetic-local",
        }
