from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class OrderCreateRequest(BaseModel):
    symbol: str = Field(default="BTC/USDT")
    exchange_name: str = Field(default="binance")
    side: str = Field(default="buy")
    order_type: str = Field(default="market")
    execution_mode: str = Field(default="paper")
    quantity: float = Field(default=0.01, gt=0)
    requested_price: float = Field(default=50000.0, gt=0)
    limit_price: float | None = Field(default=None)
    stop_price: float | None = Field(default=None)
    bot_id: str | None = None
    metadata_json: dict[str, Any] = Field(default_factory=dict)


class OrderCancelResponse(BaseModel):
    id: str
    status: str


class OrderResponse(BaseModel):
    id: str
    bot_id: str | None
    symbol: str
    exchange_name: str
    side: str
    order_type: str
    status: str
    execution_mode: str
    quantity: float
    requested_price: float
    limit_price: float | None
    stop_price: float | None
    filled_quantity: float
    filled_price: float | None
    exchange_order_id: str | None
    risk_snapshot: dict[str, Any]
    compliance_snapshot: dict[str, Any]
    metadata_json: dict[str, Any]
    error_message: str | None
    created_at: datetime
    updated_at: datetime


class OrderEventResponse(BaseModel):
    id: str
    order_id: str
    event_type: str
    payload_json: dict[str, Any]
    created_at: datetime


class OrderStreamEvent(BaseModel):
    channel: str = "orders"
    order_id: str
    status: str
    payload: dict[str, Any] = Field(default_factory=dict)
