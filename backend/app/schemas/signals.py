from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class SignalRequest(BaseModel):
    symbol: str = Field(default="BTC/USDT")
    features: list[float]


class SignalResponse(BaseModel):
    symbol: str
    score: float
    direction: str
    confidence: float


class TradingViewAlertRequest(BaseModel):
    symbol: str
    action: str
    price: float
    strategy: str = "TradingView"
    timeframe: str = "1h"
    comment: str | None = None
    passphrase: str | None = None
    payload: dict[str, Any] = Field(default_factory=dict)


class SignalEnqueueResponse(BaseModel):
    signal_id: str
    queued: bool


class TradingViewSignalIngestRequest(BaseModel):
    symbol: str
    action: str
    price: float
    strategy: str = "TradingView"
    timeframe: str = "1h"
    comment: str | None = None
    confidence: float = Field(default=0.6, ge=0.0, le=1.0)
    passphrase: str | None = None
    payload: dict[str, Any] = Field(default_factory=dict)


class AISignalIngestRequest(BaseModel):
    symbol: str
    features: list[float]
    confidence_floor: float = Field(default=0.0, ge=0.0, le=1.0)
    payload: dict[str, Any] = Field(default_factory=dict)


class SignalEnvelope(BaseModel):
    signal_id: str
    source: str
    symbol: str
    direction: str
    confidence: float
    price: float
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
