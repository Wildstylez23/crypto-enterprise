from __future__ import annotations

from app.infrastructure.exchange.freqtrade_adapter import FreqtradeShellAdapter


class FreqtradeBacktestExecution:
    """Thin orchestration wrapper for the Freqtrade shell adapter."""

    def __init__(self) -> None:
        self.adapter = FreqtradeShellAdapter()

    async def run(self, *, strategy_name: str, symbol: str, timeframe: str, timerange: str):
        return await self.adapter.run_backtest(
            strategy_name=strategy_name,
            symbol=symbol,
            timeframe=timeframe,
            timerange=timerange,
        )
