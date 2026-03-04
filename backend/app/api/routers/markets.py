from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Request

from app.api.deps import get_market_service
from app.application.services.market_service import MarketService

router = APIRouter(prefix="/markets", tags=["markets"])


@router.get("")
async def list_markets(
    request: Request,
    exchange: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=200),
    service: MarketService = Depends(get_market_service),
) -> dict:
    items = await service.snapshot(exchange=exchange, limit=limit)
    await request.app.state.ws_manager.broadcast_json(
        "markets", {"channel": "markets", "type": "market.snapshot", "items": items[:25]}
    )
    return {"items": items}


@router.get("/movers")
async def strongest_movers(
    exchange: str | None = Query(default=None),
    limit: int = Query(default=5, ge=1, le=20),
    service: MarketService = Depends(get_market_service),
) -> dict:
    return {"items": await service.movers(exchange=exchange, limit=limit)}
