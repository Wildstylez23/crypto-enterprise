from __future__ import annotations

from app.core.config import get_settings
from app.core.errors import AppError
from app.domain.trading.enums import OrderType


class OrderPolicy:
    def __init__(self) -> None:
        self.settings = get_settings()

    def validate(self, symbol: str, quantity: float, price: float, order_type: str) -> None:
        notional = quantity * price
        if symbol.upper() in self.settings.restricted_symbols_list:
            raise AppError(f"Symbol {symbol} is restricted by policy.", status_code=422)
        if notional > self.settings.max_order_notional:
            raise AppError(
                f"Notional {notional:.2f} exceeds max order notional {self.settings.max_order_notional:.2f}.",
                status_code=422,
            )
        if quantity <= 0:
            raise AppError("Quantity must be greater than zero.", status_code=422)
        if price <= 0:
            raise AppError("Price must be greater than zero.", status_code=422)
        if order_type not in {OrderType.MARKET.value, OrderType.LIMIT.value, OrderType.STOP.value}:
            raise AppError("Invalid order type.", status_code=422)
