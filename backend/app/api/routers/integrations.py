from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_order_service, get_trade_service
from app.application.services.order_service import OrderService
from app.application.services.trade_service import TradeService
from app.core.errors import AppError
from app.infrastructure.exchange.tradingview_alerts import normalize_alert
from app.schemas.orders import OrderCreateRequest
from app.schemas.signals import TradingViewAlertRequest
from app.schemas.trades import TradeResponse

router = APIRouter(prefix="/integrations", tags=["integrations"])


@router.post("/tradingview/alerts", response_model=TradeResponse)
async def ingest_tradingview_alert(
    payload: TradingViewAlertRequest,
    order_service: OrderService = Depends(get_order_service),
    trade_service: TradeService = Depends(get_trade_service),
) -> TradeResponse:
    alert = normalize_alert(payload)
    quantity = float(alert["payload"].get("quantity", 0.01))
    order = await order_service.create_order(
        OrderCreateRequest(
            symbol=alert["symbol"],
            exchange_name=str(alert["payload"].get("exchange_name", "binance")),
            side="buy" if alert["action"] in {"buy", "long"} else "sell",
            order_type=str(alert["payload"].get("order_type", "market")).lower(),
            execution_mode=str(alert["payload"].get("execution_mode", "paper")).lower(),
            quantity=quantity,
            requested_price=float(alert["price"]),
            limit_price=float(alert["payload"]["limit_price"]) if "limit_price" in alert["payload"] else None,
            stop_price=float(alert["payload"]["stop_price"]) if "stop_price" in alert["payload"] else None,
            metadata_json={
                "strategy": alert["strategy"],
                "timeframe": alert["timeframe"],
                "comment": alert["comment"],
                **alert["payload"],
            },
        ),
        source="tradingview",
    )

    trade = await trade_service.get_by_order_id(order.id)
    if trade is None:
        raise AppError("Order was accepted but no trade was recorded.", status_code=409)
    return TradeResponse.model_validate(trade, from_attributes=True)
