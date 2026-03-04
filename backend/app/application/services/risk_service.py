from __future__ import annotations

from app.core.config import get_settings
from app.core.errors import AppError
from app.risk.policies.order_policy import OrderPolicy


class RiskService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.order_policy = OrderPolicy()

    def validate_notional(self, symbol: str, quantity: float, price: float) -> None:
        self.order_policy.validate(symbol=symbol, quantity=quantity, price=price, order_type="market")

    def validate_order(self, symbol: str, quantity: float, price: float, order_type: str) -> None:
        self.order_policy.validate(symbol=symbol, quantity=quantity, price=price, order_type=order_type)

    def validate_daily_loss(self, realized_loss: float) -> None:
        if realized_loss > self.settings.daily_loss_cap:
            raise AppError("Daily loss cap exceeded.", status_code=422)
