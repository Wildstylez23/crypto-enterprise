from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class BacktestResult:
    ok: bool
    result: dict[str, Any]
    logs: str


class FreqtradeRunner:
    """
    Runs Freqtrade backtesting via CLI.
    - If `freqtrade` binary is missing, returns a mock result (so dev env still runs).
    """

    def __init__(self, freqtrade_bin: str | None = None) -> None:
        self.freqtrade_bin = freqtrade_bin or os.getenv("FREQTRADE_BIN", "freqtrade")

    def run_backtest(self, timerange: str, config: dict[str, Any]) -> BacktestResult:
        if shutil.which(self.freqtrade_bin) is None:
            logs = "freqtrade binary not found; returning mock backtest result."
            return BacktestResult(
                ok=False,
                result={
                    "engine": "freqtrade",
                    "timerange": timerange,
                    "note": "Install freqtrade in worker image to run real backtests.",
                },
                logs=logs,
            )

        with tempfile.TemporaryDirectory(prefix="backtest_") as td:
            tdir = Path(td)
            config_path = tdir / "config.json"
            config_path.write_text(json.dumps(config, indent=2), encoding="utf-8")

            cmd = [
                self.freqtrade_bin,
                "backtesting",
                "--config",
                str(config_path),
                "--timerange",
                timerange,
            ]

            p = subprocess.run(cmd, capture_output=True, text=True)
            logs = (p.stdout or "") + "\n" + (p.stderr or "")
            ok = p.returncode == 0

            # We keep result as raw logs in v1; you can parse Freqtrade output later.
            result = {"engine": "freqtrade", "timerange": timerange, "returncode": p.returncode}
            return BacktestResult(ok=ok, result=result, logs=logs)
