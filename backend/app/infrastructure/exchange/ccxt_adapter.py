from __future__ import annotations

from typing import Any

import ccxt.async_support as ccxt  # type: ignore


class ExchangeAdapter:
    def __init__(self, exchange_name: str = "binance") -> None:
        self.exchange_name = exchange_name
        self._exchange_class = getattr(ccxt, exchange_name)

    async def fetch_ticker(self, symbol: str) -> dict[str, Any]:
        exchange = self._exchange_class({"enableRateLimit": True})
        try:
            return await exchange.fetch_ticker(symbol)
        finally:
            await exchange.close()
