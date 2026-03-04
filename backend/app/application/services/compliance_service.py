from __future__ import annotations

from app.infrastructure.compliance.monitor import ComplianceMonitor


class ComplianceService:
    def __init__(self) -> None:
        self.monitor = ComplianceMonitor()

    def evaluate(self, symbol: str, notional: float) -> dict:
        return self.monitor.evaluate_signal(symbol=symbol, notional=notional)
