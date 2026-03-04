from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class BacktestCreateRequest(BaseModel):
    strategy_name: str = Field(..., examples=["EnterpriseTraderStrategy"])
    symbol: str = Field(default="BTC/USDT")
    timeframe: str = Field(default="1h")
    start_date: datetime
    end_date: datetime
    parameters: dict[str, Any] = Field(default_factory=dict)


class BacktestRunResponse(BaseModel):
    id: str
    strategy_name: str
    symbol: str
    timeframe: str
    status: str
    engine: str
    start_date: datetime
    end_date: datetime
    parameters: dict[str, Any]
    result_summary: dict[str, Any] | None = None
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime


class BacktestEvent(BaseModel):
    channel: str = "backtests"
    run_id: str
    status: str
    summary: dict[str, Any] | None = None
