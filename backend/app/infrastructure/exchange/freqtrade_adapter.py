from __future__ import annotations

import asyncio
import json
import re
import shlex
import shutil
from dataclasses import dataclass
from pathlib import Path

from app.core.config import get_settings


@dataclass
class BacktestShellResult:
    summary: dict
    raw_output: str


class FreqtradeShellAdapter:
    def __init__(self) -> None:
        self.settings = get_settings()

    async def run_backtest(self, strategy_name: str, symbol: str, timeframe: str, timerange: str) -> BacktestShellResult:
        if not self._command_available():
            if self.settings.allow_fake_backtests:
                summary = {
                    "engine": "freqtrade-shell",
                    "mode": "stub",
                    "strategy": strategy_name,
                    "symbol": symbol,
                    "timeframe": timeframe,
                    "timerange": timerange,
                    "trades": 42,
                    "profit_pct": 5.2,
                    "max_drawdown_pct": -2.1,
                    "sharpe": 1.34,
                    "note": "Stub result because Freqtrade CLI was not available."
                }
                return BacktestShellResult(summary=summary, raw_output=json.dumps(summary))
            raise RuntimeError("Freqtrade command not available. Configure FREQTRADE_CMD or enable fake backtests.")

        command = shlex.split(self.settings.freqtrade_cmd) + [
            "backtesting",
            "--config",
            self.settings.freqtrade_config_path,
            "--strategy-path",
            self.settings.freqtrade_strategy_path,
            "--strategy",
            strategy_name,
            "--timeframe",
            timeframe,
            "--timerange",
            timerange,
            "--export",
            "none",
        ]
        process = await asyncio.create_subprocess_exec(
            *command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )
        stdout, _ = await process.communicate()
        raw_output = stdout.decode()
        if process.returncode != 0:
            raise RuntimeError(raw_output.strip() or "Freqtrade backtest failed.")
        return BacktestShellResult(summary=self._parse_summary(raw_output, strategy_name, symbol, timeframe), raw_output=raw_output)

    def _command_available(self) -> bool:
        command = shlex.split(self.settings.freqtrade_cmd)[0]
        if Path(command).exists():
            return True
        return shutil.which(command) is not None

    def _parse_summary(self, raw_output: str, strategy_name: str, symbol: str, timeframe: str) -> dict:
        def find(pattern: str, default: float = 0.0) -> float:
            match = re.search(pattern, raw_output, re.IGNORECASE)
            if not match:
                return default
            return float(match.group(1))

        return {
            "engine": "freqtrade-shell",
            "mode": "real",
            "strategy": strategy_name,
            "symbol": symbol,
            "timeframe": timeframe,
            "trades": int(find(r"Total trades\s*[:|]\s*(\d+)", 0)),
            "profit_pct": find(r"Total profit %\s*[:|]\s*(-?\d+(?:\.\d+)?)", 0.0),
            "max_drawdown_pct": find(r"Max drawdown\s*[:|]\s*(-?\d+(?:\.\d+)?)", 0.0),
            "raw_excerpt": raw_output[-1000:],
        }
