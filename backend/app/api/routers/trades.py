from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_trade_service
from app.application.services.trade_service import TradeService
from app.schemas.trades import TradeResponse

router = APIRouter(prefix="/trades", tags=["trades"])


@router.get("", response_model=list[TradeResponse])
async def list_trades(service: TradeService = Depends(get_trade_service)) -> list[TradeResponse]:
    trades = await service.list_trades()
    return [TradeResponse.model_validate(trade, from_attributes=True) for trade in trades]
