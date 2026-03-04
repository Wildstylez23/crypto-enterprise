from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_news_service
from app.application.services.news_service import NewsService

router = APIRouter(prefix="/news", tags=["news"])


@router.get("")
async def list_news(
    limit: int = Query(default=30, ge=1, le=100),
    service: NewsService = Depends(get_news_service),
) -> dict:
    return await service.list_news(limit=limit)


@router.post("/refresh")
async def refresh_news(
    limit: int = Query(default=30, ge=1, le=100),
    service: NewsService = Depends(get_news_service),
) -> dict:
    return await service.refresh(limit=limit)
