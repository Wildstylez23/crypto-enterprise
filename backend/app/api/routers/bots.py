from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_bot_service
from app.application.services.bot_service import BotService
from app.core.errors import AppError
from app.schemas.bots import BotCreateRequest, BotResponse, BotStatusResponse, BotUpdateRequest

router = APIRouter(prefix="/bots", tags=["bots"])


@router.post("", response_model=BotResponse, status_code=201)
async def create_bot(payload: BotCreateRequest, service: BotService = Depends(get_bot_service)) -> BotResponse:
    bot = await service.create(payload)
    return BotResponse.model_validate(bot, from_attributes=True)


@router.get("", response_model=list[BotResponse])
async def list_bots(service: BotService = Depends(get_bot_service)) -> list[BotResponse]:
    bots = await service.list()
    return [BotResponse.model_validate(bot, from_attributes=True) for bot in bots]


@router.get("/{bot_id}", response_model=BotResponse)
async def get_bot(bot_id: str, service: BotService = Depends(get_bot_service)) -> BotResponse:
    bot = await service.get(bot_id)
    if bot is None:
        raise AppError("Bot not found.", status_code=404)
    return BotResponse.model_validate(bot, from_attributes=True)


@router.patch("/{bot_id}", response_model=BotResponse)
async def update_bot(
    bot_id: str,
    payload: BotUpdateRequest,
    service: BotService = Depends(get_bot_service),
) -> BotResponse:
    bot = await service.update(bot_id=bot_id, payload=payload)
    return BotResponse.model_validate(bot, from_attributes=True)


@router.post("/{bot_id}/start", response_model=BotStatusResponse)
async def start_bot(bot_id: str, service: BotService = Depends(get_bot_service)) -> BotStatusResponse:
    bot = await service.start(bot_id)
    return BotStatusResponse(id=bot.id, status=bot.status)


@router.post("/{bot_id}/stop", response_model=BotStatusResponse)
async def stop_bot(bot_id: str, service: BotService = Depends(get_bot_service)) -> BotStatusResponse:
    bot = await service.stop(bot_id)
    return BotStatusResponse(id=bot.id, status=bot.status)
