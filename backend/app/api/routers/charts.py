from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_platform_data_service
from app.application.services.platform_data_service import PlatformDataService
from app.schemas.platform import ChartCandlesRequest

router = APIRouter(prefix="/charts", tags=["charts"])


@router.post("/candles")
async def chart_candles(
    payload: ChartCandlesRequest,
    service: PlatformDataService = Depends(get_platform_data_service),
) -> dict:
    return {"items": service.chart_candles(symbol=payload.symbol, limit=payload.limit)}


@router.get("/analysis")
async def chart_analysis(service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    return service.chart_analysis()


@router.get("/opportunities")
async def chart_opportunities(service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    return {"items": service.chart_opportunities()}


@router.get("/recommended-settings")
async def chart_recommended_settings(service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    return {"items": service.chart_recommended_settings()}
