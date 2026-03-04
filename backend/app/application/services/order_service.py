from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import structlog
from redis.asyncio import Redis
from sqlalchemy import desc, select

from app.application.services.compliance_service import ComplianceService
from app.application.services.risk_service import RiskService
from app.application.services.trade_service import TradeService
from app.core.config import get_settings
from app.core.db import async_session_factory
from app.core.errors import AppError
from app.core.metrics import orders_finalized_total, orders_submitted_total
from app.domain.trading.enums import ExecutionMode, OrderStatus, OrderType
from app.exchange.ccxt_execution_adapter import CcxtExecutionAdapter
from app.exchange.paper_adapter import PaperExecutionAdapter
from app.infrastructure.database.models import Order, OrderEvent
from app.realtime.manager import WebSocketManager
from app.schemas.orders import OrderCreateRequest

logger = structlog.get_logger(__name__)


class OrderService:
    def __init__(
        self,
        ws_manager: WebSocketManager,
        redis_client: Redis | None = None,
        trade_service: TradeService | None = None,
        risk_service: RiskService | None = None,
        compliance_service: ComplianceService | None = None,
    ) -> None:
        self.settings = get_settings()
        self.ws_manager = ws_manager
        self.redis_client = redis_client
        self.trade_service = trade_service or TradeService()
        self.risk_service = risk_service or RiskService()
        self.compliance_service = compliance_service or ComplianceService()
        self.paper_adapter = PaperExecutionAdapter()
        self.live_adapter = CcxtExecutionAdapter()

    async def create_order(self, payload: OrderCreateRequest, source: str = "manual") -> Order:
        orders_submitted_total.inc()
        symbol = payload.symbol.upper()
        side = payload.side.lower()
        order_type = payload.order_type.lower()
        execution_mode = payload.execution_mode.lower()
        exchange_name = payload.exchange_name.lower()

        validation_price = self._resolve_validation_price(
            order_type=order_type,
            requested_price=payload.requested_price,
            limit_price=payload.limit_price,
            stop_price=payload.stop_price,
        )

        risk_snapshot = {
            "symbol": symbol,
            "quantity": payload.quantity,
            "price": validation_price,
            "max_order_notional": self.settings.max_order_notional,
        }
        compliance_snapshot = self.compliance_service.evaluate(symbol, payload.quantity * validation_price)

        order: Order | None = None
        try:
            self.risk_service.validate_order(symbol=symbol, quantity=payload.quantity, price=validation_price, order_type=order_type)
            if compliance_snapshot.get("flagged"):
                raise AppError(
                    f"Compliance policy flagged order: {','.join(compliance_snapshot.get('reasons', [])) or 'unknown'}",
                    status_code=422,
                )

            async with async_session_factory() as session:
                order = Order(
                    bot_id=payload.bot_id,
                    symbol=symbol,
                    exchange_name=exchange_name,
                    side=side,
                    order_type=order_type,
                    status=OrderStatus.ACCEPTED.value,
                    execution_mode=execution_mode,
                    quantity=payload.quantity,
                    requested_price=payload.requested_price,
                    limit_price=payload.limit_price,
                    stop_price=payload.stop_price,
                    risk_snapshot=risk_snapshot,
                    compliance_snapshot=compliance_snapshot,
                    metadata_json={"source": source, **payload.metadata_json},
                    error_message=None,
                )
                session.add(order)
                await session.flush()
                session.add(
                    OrderEvent(
                        order_id=order.id,
                        event_type="accepted",
                        payload_json={"source": source, "execution_mode": execution_mode},
                        created_at=datetime.now(timezone.utc),
                    )
                )
                await session.commit()
                await session.refresh(order)

            adapter = self._resolve_adapter(execution_mode)
            execution_result = await adapter.place_order(
                exchange_name=exchange_name,
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=payload.quantity,
                requested_price=payload.requested_price,
                limit_price=payload.limit_price,
                stop_price=payload.stop_price,
            )

            async with async_session_factory() as session:
                persisted = await session.get(Order, order.id)
                if persisted is None:
                    raise AppError("Order disappeared while updating execution state.", status_code=500)
                persisted.status = execution_result.status
                persisted.filled_quantity = execution_result.filled_quantity
                persisted.filled_price = execution_result.filled_price
                persisted.exchange_order_id = execution_result.exchange_order_id
                persisted.error_message = None
                session.add(
                    OrderEvent(
                        order_id=persisted.id,
                        event_type="execution",
                        payload_json=execution_result.payload or {},
                        created_at=datetime.now(timezone.utc),
                    )
                )
                await session.commit()
                await session.refresh(persisted)
                order = persisted

            if order.status == OrderStatus.FILLED.value:
                trade = await self.trade_service.record_signal_trade(
                    symbol=order.symbol,
                    side=order.side,
                    price=order.filled_price or order.requested_price,
                    source=source,
                    metadata_json={"quantity": order.filled_quantity, "order_type": order.order_type},
                    order_id=order.id,
                    bot_id=order.bot_id,
                    execution_mode=order.execution_mode,
                    exchange_name=order.exchange_name,
                )
                await self._publish_trade(trade)

            orders_finalized_total.labels(status=order.status).inc()
            await self._publish_order(order)
            return order
        except AppError as exc:
            logger.warning("order_rejected", symbol=symbol, side=side, order_type=order_type, reason=exc.message)
            rejected = await self._persist_rejected_order(
                payload=payload,
                symbol=symbol,
                side=side,
                order_type=order_type,
                execution_mode=execution_mode,
                exchange_name=exchange_name,
                risk_snapshot=risk_snapshot,
                compliance_snapshot=compliance_snapshot,
                source=source,
                error=exc.message,
                existing_order_id=order.id if order is not None else None,
            )
            orders_finalized_total.labels(status=rejected.status).inc()
            await self._publish_order(rejected)
            raise
        except Exception as exc:
            logger.exception("order_failed", symbol=symbol, side=side, order_type=order_type)
            message = str(exc)
            failed = await self._persist_rejected_order(
                payload=payload,
                symbol=symbol,
                side=side,
                order_type=order_type,
                execution_mode=execution_mode,
                exchange_name=exchange_name,
                risk_snapshot=risk_snapshot,
                compliance_snapshot=compliance_snapshot,
                source=source,
                error=message,
                existing_order_id=order.id if order is not None else None,
                failed=True,
            )
            orders_finalized_total.labels(status=failed.status).inc()
            await self._publish_order(failed)
            raise AppError(message, status_code=500) from exc

    async def list_orders(self, limit: int = 100) -> list[Order]:
        async with async_session_factory() as session:
            result = await session.execute(select(Order).order_by(desc(Order.created_at)).limit(limit))
            return list(result.scalars().all())

    async def get_order(self, order_id: str) -> Order | None:
        async with async_session_factory() as session:
            return await session.get(Order, order_id)

    async def cancel_order(self, order_id: str) -> Order:
        async with async_session_factory() as session:
            order = await session.get(Order, order_id)
            if order is None:
                raise AppError("Order not found.", status_code=404)
            if order.status in {OrderStatus.CANCELED.value, OrderStatus.FILLED.value}:
                return order

            if order.execution_mode == ExecutionMode.LIVE.value and order.exchange_order_id:
                await self.live_adapter.cancel_order(
                    exchange_name=order.exchange_name,
                    symbol=order.symbol,
                    exchange_order_id=order.exchange_order_id,
                )

            order.status = OrderStatus.CANCELED.value
            order.error_message = None
            session.add(
                OrderEvent(
                    order_id=order.id,
                    event_type="canceled",
                    payload_json={"reason": "user_requested"},
                    created_at=datetime.now(timezone.utc),
                )
            )
            await session.commit()
            await session.refresh(order)

        await self._publish_order(order)
        return order

    def _resolve_validation_price(
        self,
        *,
        order_type: str,
        requested_price: float,
        limit_price: float | None,
        stop_price: float | None,
    ) -> float:
        if order_type == OrderType.LIMIT.value:
            if limit_price is None:
                raise AppError("limit_price is required for limit orders.", status_code=422)
            return limit_price
        if order_type == OrderType.STOP.value:
            if stop_price is None:
                raise AppError("stop_price is required for stop orders.", status_code=422)
            return stop_price
        return requested_price

    def _resolve_adapter(self, execution_mode: str):
        if execution_mode == ExecutionMode.LIVE.value:
            if not self.settings.live_execution_enabled:
                raise AppError("Live execution is disabled by configuration.", status_code=422)
            return self.live_adapter
        return self.paper_adapter

    async def _persist_rejected_order(
        self,
        *,
        payload: OrderCreateRequest,
        symbol: str,
        side: str,
        order_type: str,
        execution_mode: str,
        exchange_name: str,
        risk_snapshot: dict[str, Any],
        compliance_snapshot: dict[str, Any],
        source: str,
        error: str,
        existing_order_id: str | None,
        failed: bool = False,
    ) -> Order:
        event_type = "failed" if failed else "rejected"
        target_status = OrderStatus.FAILED.value if failed else OrderStatus.REJECTED.value

        async with async_session_factory() as session:
            if existing_order_id:
                order = await session.get(Order, existing_order_id)
                if order is None:
                    raise AppError("Order not found while rejecting.", status_code=404)
                order.status = target_status
                order.error_message = error
            else:
                order = Order(
                    bot_id=payload.bot_id,
                    symbol=symbol,
                    exchange_name=exchange_name,
                    side=side,
                    order_type=order_type,
                    status=target_status,
                    execution_mode=execution_mode,
                    quantity=payload.quantity,
                    requested_price=payload.requested_price,
                    limit_price=payload.limit_price,
                    stop_price=payload.stop_price,
                    risk_snapshot=risk_snapshot,
                    compliance_snapshot=compliance_snapshot,
                    metadata_json={"source": source, **payload.metadata_json},
                    error_message=error,
                )
                session.add(order)
                await session.flush()

            session.add(
                OrderEvent(
                    order_id=order.id,
                    event_type=event_type,
                    payload_json={"error": error},
                    created_at=datetime.now(timezone.utc),
                )
            )
            await session.commit()
            await session.refresh(order)
            return order

    async def _publish_order(self, order: Order) -> None:
        payload = {
            "channel": "orders",
            "order_id": order.id,
            "status": order.status,
            "symbol": order.symbol,
            "side": order.side,
            "order_type": order.order_type,
            "execution_mode": order.execution_mode,
            "filled_quantity": order.filled_quantity,
            "filled_price": order.filled_price,
        }
        await self.ws_manager.broadcast_json("orders", payload)
        if self.redis_client is not None:
            await self.redis_client.publish("orders", str(payload))

    async def _publish_trade(self, trade) -> None:
        payload = {
            "channel": "trades",
            "trade_id": trade.id,
            "symbol": trade.symbol,
            "side": trade.side,
            "price": trade.price,
            "source": trade.source,
        }
        await self.ws_manager.broadcast_json("trades", payload)
        if self.redis_client is not None:
            await self.redis_client.publish("trades", str(payload))
