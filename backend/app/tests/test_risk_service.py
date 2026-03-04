import pytest

from app.application.services.risk_service import RiskService
from app.core.errors import AppError


def test_risk_service_accepts_small_notional() -> None:
    service = RiskService()
    service.validate_notional("BTC/USDT", quantity=0.01, price=1000)


def test_risk_service_rejects_restricted_symbol() -> None:
    service = RiskService()
    with pytest.raises(AppError):
        service.validate_notional("XMR/USDT", quantity=1, price=100)
