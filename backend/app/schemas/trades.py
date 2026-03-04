from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel


class TradeResponse(BaseModel):
    id: str
    symbol: str
    side: str
    quantity: float
    price: float
    source: str
    metadata_json: dict[str, Any]
    order_id: str | None = None
    bot_id: str | None = None
    execution_mode: str | None = None
    exchange_name: str | None = None
    created_at: datetime
