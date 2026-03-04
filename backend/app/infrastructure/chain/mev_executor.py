from __future__ import annotations


class CrossChainMEVExecutor:
    async def simulate_bundle(self, route: list[str], expected_edge: float) -> dict:
        return {
            "enabled": False,
            "route": route,
            "expected_edge": expected_edge,
            "message": "Cross-chain MEV module scaffold only.",
        }
