from __future__ import annotations

from app.core.config import get_settings


class ComplianceMonitor:
    def evaluate_signal(self, symbol: str, notional: float) -> dict:
        settings = get_settings()
        restricted = symbol.upper() in settings.restricted_symbols_list
        flagged = restricted or notional > settings.max_order_notional
        reasons: list[str] = []
        if restricted:
            reasons.append("restricted_symbol")
        if notional > settings.max_order_notional:
            reasons.append("max_order_notional_exceeded")
        return {"flagged": flagged, "reasons": reasons}
