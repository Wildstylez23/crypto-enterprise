from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_platform_data_service
from app.application.services.platform_data_service import PlatformDataService
from app.core.errors import AppError
from app.schemas.platform import AlertCreateRequest, AlertUpdateRequest

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.post("", status_code=201)
async def create_alert(
    payload: AlertCreateRequest,
    service: PlatformDataService = Depends(get_platform_data_service),
) -> dict:
    return service.create_alert(payload.model_dump())


@router.get("")
async def list_alerts(service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    return {"items": service.list_alerts()}


@router.patch("/{alert_id}")
async def update_alert(
    alert_id: str,
    payload: AlertUpdateRequest,
    service: PlatformDataService = Depends(get_platform_data_service),
) -> dict:
    updated = service.update_alert(alert_id=alert_id, payload=payload.model_dump(exclude_none=True))
    if updated is None:
        raise AppError("Alert not found.", status_code=404)
    return updated


@router.delete("/{alert_id}")
async def delete_alert(alert_id: str, service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    deleted = service.delete_alert(alert_id=alert_id)
    if not deleted:
        raise AppError("Alert not found.", status_code=404)
    return {"deleted": True}
