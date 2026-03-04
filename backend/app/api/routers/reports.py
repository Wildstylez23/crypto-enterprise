from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_platform_data_service
from app.application.services.platform_data_service import PlatformDataService
from app.schemas.platform import ReportExportRequest

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("")
async def list_reports(service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    return {"items": service.reports()}


@router.post("/export", status_code=202)
async def export_report(
    payload: ReportExportRequest,
    service: PlatformDataService = Depends(get_platform_data_service),
) -> dict:
    return service.export_report(report_type=payload.report_type, fmt=payload.format)
