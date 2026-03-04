from __future__ import annotations


class AMLKYCProvider:
    async def screen_wallet(self, wallet_address: str) -> dict:
        return {
            "wallet_address": wallet_address,
            "screened": False,
            "status": "scaffold",
        }
