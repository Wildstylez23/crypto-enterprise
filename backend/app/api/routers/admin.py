from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_platform_data_service
from app.application.services.platform_data_service import PlatformDataService

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users")
async def list_users(service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    return {"items": service.admin_users()}


@router.get("/api-keys")
async def list_api_keys(service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    return {"items": service.admin_api_keys()}


@router.get("/exchange-accounts")
async def list_exchange_accounts(service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    return {"items": service.admin_exchange_accounts()}


@router.get("/system-health")
async def system_health(service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    return service.admin_system_health()


@router.get("/logs")
async def list_logs(service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    return {"items": service.admin_logs()}
