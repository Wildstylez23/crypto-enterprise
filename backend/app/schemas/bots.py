from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class BotCreateRequest(BaseModel):
    name: str
    enabled: bool = True
    exchange_name: str = "binance"
    symbols: list[str] = Field(default_factory=lambda: ["BTC/USDT"])
    signal_sources: list[str] = Field(default_factory=lambda: ["tradingview", "ai"])
    min_confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    execution_mode: str = "paper"
    order_type: str = "market"
    order_notional_usd: float = Field(default=100.0, gt=0)


class BotUpdateRequest(BaseModel):
    name: str | None = None
    enabled: bool | None = None
    exchange_name: str | None = None
    symbols: list[str] | None = None
    signal_sources: list[str] | None = None
    min_confidence: float | None = Field(default=None, ge=0.0, le=1.0)
    execution_mode: str | None = None
    order_type: str | None = None
    order_notional_usd: float | None = Field(default=None, gt=0)


class BotResponse(BaseModel):
    id: str
    name: str
    status: str
    enabled: bool
    exchange_name: str
    symbols_json: list[str]
    signal_sources_json: list[str]
    min_confidence: float
    execution_mode: str
    order_type: str
    order_notional_usd: float
    last_error: str | None
    last_seen_at: datetime | None
    created_at: datetime
    updated_at: datetime


class BotStatusResponse(BaseModel):
    id: str
    status: str


class BotStreamEvent(BaseModel):
    channel: str = "bots"
    bot_id: str
    status: str
