from __future__ import annotations


class PrimeBrokerClient:
    """Scaffold for PB financing / allocation hooks."""

    async def healthcheck(self) -> dict:
        return {"enabled": False, "status": "scaffold"}

    async def allocate_margin(self, venue: str, amount: float) -> dict:
        return {"enabled": False, "venue": venue, "amount": amount}
