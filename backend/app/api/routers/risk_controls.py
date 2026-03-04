from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_platform_data_service
from app.application.services.platform_data_service import PlatformDataService
from app.schemas.platform import RiskLimitsUpdateRequest

router = APIRouter(prefix="/risk", tags=["risk"])


@router.get("/limits")
async def get_risk_limits(service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    return service.get_risk_limits()


@router.put("/limits")
async def update_risk_limits(
    payload: RiskLimitsUpdateRequest,
    service: PlatformDataService = Depends(get_platform_data_service),
) -> dict:
    updates = payload.model_dump(exclude_none=True)
    return service.set_risk_limits(updates)


@router.get("/exposure")
async def risk_exposure(service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    return service.risk_exposure()
