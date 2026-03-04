from __future__ import annotations

from dataclasses import dataclass


@dataclass
class FixOrder:
    symbol: str
    side: str
    quantity: float
    price: float


class FixGateway:
    """Shell adapter for future institutional FIX connectivity."""

    async def connect(self) -> bool:
        return False

    async def send_order(self, order: FixOrder) -> dict:
        return {
            "enabled": False,
            "message": "FIX gateway scaffold only.",
            "order": order.__dict__,
        }
