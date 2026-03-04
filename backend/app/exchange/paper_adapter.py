from __future__ import annotations

import uuid

from app.exchange.base import ExchangeExecutionAdapter, ExchangeOrderResult


class PaperExecutionAdapter(ExchangeExecutionAdapter):
    async def place_order(
        self,
        *,
        exchange_name: str,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        requested_price: float,
        limit_price: float | None,
        stop_price: float | None,
    ) -> ExchangeOrderResult:
        if order_type == "market":
            fill_price = requested_price
        elif order_type == "limit":
            fill_price = limit_price if limit_price is not None else requested_price
        else:
            fill_price = stop_price if stop_price is not None else requested_price

        return ExchangeOrderResult(
            status="filled",
            filled_quantity=quantity,
            filled_price=fill_price,
            exchange_order_id=f"paper-{uuid.uuid4()}",
            payload={
                "exchange_name": exchange_name,
                "symbol": symbol,
                "side": side,
                "order_type": order_type,
                "mode": "paper",
            },
        )

    async def cancel_order(self, *, exchange_name: str, symbol: str, exchange_order_id: str) -> dict:
        return {
            "status": "canceled",
            "exchange_name": exchange_name,
            "symbol": symbol,
            "exchange_order_id": exchange_order_id,
            "mode": "paper",
        }

    async def fetch_order(self, *, exchange_name: str, symbol: str, exchange_order_id: str) -> dict:
        return {
            "id": exchange_order_id,
            "symbol": symbol,
            "status": "filled",
            "exchange_name": exchange_name,
            "mode": "paper",
        }

    async def fetch_ticker(self, *, exchange_name: str, symbol: str) -> dict:
        return {
            "symbol": symbol,
            "last": 0.0,
            "bid": 0.0,
            "ask": 0.0,
            "exchange_name": exchange_name,
            "mode": "paper",
        }
