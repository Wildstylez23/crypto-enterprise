from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class ExchangeOrderResult:
    status: str
    filled_quantity: float
    filled_price: float
    exchange_order_id: str | None = None
    payload: dict[str, Any] | None = None


class ExchangeExecutionAdapter(ABC):
    @abstractmethod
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
        raise NotImplementedError

    @abstractmethod
    async def cancel_order(self, *, exchange_name: str, symbol: str, exchange_order_id: str) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def fetch_order(self, *, exchange_name: str, symbol: str, exchange_order_id: str) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def fetch_ticker(self, *, exchange_name: str, symbol: str) -> dict[str, Any]:
        raise NotImplementedError
