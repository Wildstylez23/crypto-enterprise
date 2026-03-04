from __future__ import annotations

from typing import Any

from app.core.config import get_settings
from app.core.errors import AppError


def normalize_alert(payload: Any) -> dict:
    settings = get_settings()
    if payload.passphrase and payload.passphrase != settings.tradingview_webhook_secret:
        raise AppError("Invalid TradingView passphrase.", status_code=403)

    return {
        "symbol": payload.symbol.upper(),
        "action": payload.action.lower(),
        "price": payload.price,
        "strategy": payload.strategy,
        "timeframe": payload.timeframe,
        "comment": payload.comment,
        "payload": payload.payload,
    }
