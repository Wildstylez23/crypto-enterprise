from __future__ import annotations

from typing import Any

import ccxt.async_support as ccxt  # type: ignore

from app.core.config import get_settings
from app.core.errors import AppError
from app.exchange.base import ExchangeExecutionAdapter, ExchangeOrderResult


class CcxtExecutionAdapter(ExchangeExecutionAdapter):
    def __init__(self) -> None:
        self.settings = get_settings()

    def _build_exchange(self, exchange_name: str):
        exchange_cls = getattr(ccxt, exchange_name, None)
        if exchange_cls is None:
            raise AppError(f"Unsupported exchange: {exchange_name}", status_code=422)

        credentials = self.settings.exchange_credentials.get(exchange_name.lower())
        if not credentials:
            raise AppError(
                f"Missing credentials for exchange '{exchange_name}'. Configure EXCHANGE_CREDENTIALS_JSON.",
                status_code=422,
            )

        exchange = exchange_cls(
            {
                "enableRateLimit": True,
                "apiKey": credentials.get("apiKey"),
                "secret": credentials.get("secret"),
                "password": credentials.get("password"),
            }
        )
        return exchange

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
        if order_type == "stop":
            raise AppError("unsupported_order_type: stop is not enabled for live execution.", status_code=422)

        exchange = self._build_exchange(exchange_name)
        try:
            price = limit_price if order_type == "limit" else None
            order = await exchange.create_order(symbol=symbol, type=order_type, side=side, amount=quantity, price=price)
        except AppError:
            raise
        except Exception as exc:
            raise AppError(f"Live order placement failed: {exc}", status_code=502) from exc
        finally:
            await exchange.close()

        filled_qty = float(order.get("filled") or quantity)
        average_price = float(order.get("average") or order.get("price") or requested_price)
        return ExchangeOrderResult(
            status="filled" if order.get("status") in {"closed", "filled"} else "accepted",
            filled_quantity=filled_qty,
            filled_price=average_price,
            exchange_order_id=str(order.get("id") or ""),
            payload=order,
        )

    async def cancel_order(self, *, exchange_name: str, symbol: str, exchange_order_id: str) -> dict[str, Any]:
        exchange = self._build_exchange(exchange_name)
        try:
            result = await exchange.cancel_order(exchange_order_id, symbol)
            return result
        except AppError:
            raise
        except Exception as exc:
            raise AppError(f"Live order cancel failed: {exc}", status_code=502) from exc
        finally:
            await exchange.close()

    async def fetch_order(self, *, exchange_name: str, symbol: str, exchange_order_id: str) -> dict[str, Any]:
        exchange = self._build_exchange(exchange_name)
        try:
            result = await exchange.fetch_order(exchange_order_id, symbol)
            return result
        except AppError:
            raise
        except Exception as exc:
            raise AppError(f"Live fetch order failed: {exc}", status_code=502) from exc
        finally:
            await exchange.close()

    async def fetch_ticker(self, *, exchange_name: str, symbol: str) -> dict[str, Any]:
        exchange = self._build_exchange(exchange_name)
        try:
            result = await exchange.fetch_ticker(symbol)
            return result
        except AppError:
            raise
        except Exception as exc:
            raise AppError(f"Live fetch ticker failed: {exc}", status_code=502) from exc
        finally:
            await exchange.close()
