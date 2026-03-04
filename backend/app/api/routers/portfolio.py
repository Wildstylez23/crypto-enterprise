from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_platform_data_service
from app.application.services.platform_data_service import PlatformDataService

router = APIRouter(prefix="/portfolio", tags=["portfolio"])


@router.get("/value")
async def portfolio_value(service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    return service.portfolio_value()


@router.get("/fx")
async def portfolio_fx(service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    return service.portfolio_fx()


@router.get("/coverage")
async def portfolio_coverage(service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    return service.portfolio_coverage()


@router.get("/breakdown")
async def portfolio_breakdown(service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    return {"items": service.portfolio_breakdown()}
