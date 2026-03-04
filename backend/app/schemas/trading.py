from __future__ import annotations

import uuid
from datetime import datetime
from pydantic import BaseModel


class PositionRow(BaseModel):
    id: uuid.UUID
    symbol: str
    side: str
    qty: float
    entry_price: float
    mark_price: float
    unrealized_pnl: float
    leverage: float | None = None
    margin_mode: str | None = None
    liq_price: float | None = None
    stop_price: float | None = None
    take_profit_price: float | None = None
    bot_id: uuid.UUID | None = None
    updated_at: datetime | None = None


class OrderRow(BaseModel):
    id: uuid.UUID
    symbol: str
    type: str
    side: str
    price: float | None
    qty: float
    filled: float
    status: str
    reduce_only: bool
    created_at: datetime


class TradeRow(BaseModel):
    id: uuid.UUID
    time: datetime
    symbol: str
    side: str
    price: float
    qty: float
    fee_asset: str | None
    fee_amount: float | None
    bot_id: uuid.UUID | None = None
