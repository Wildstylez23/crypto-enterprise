from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_engine_control_service
from app.application.services.engine_control_service import EngineControlService
from app.schemas.platform import ActorRequest

router = APIRouter(prefix="/engine", tags=["engine"])


@router.get("/status")
async def engine_status(service: EngineControlService = Depends(get_engine_control_service)) -> dict:
    return service.status()


@router.post("/start")
async def engine_start(
    payload: ActorRequest,
    service: EngineControlService = Depends(get_engine_control_service),
) -> dict:
    return service.start(actor_role=payload.actor_role)


@router.post("/stop")
async def engine_stop(
    payload: ActorRequest,
    service: EngineControlService = Depends(get_engine_control_service),
) -> dict:
    return service.stop(actor_role=payload.actor_role)


@router.post("/refresh")
async def engine_refresh(
    payload: ActorRequest,
    service: EngineControlService = Depends(get_engine_control_service),
) -> dict:
    return service.refresh(actor_role=payload.actor_role)


@router.post("/kill-switch")
async def engine_kill_switch(
    payload: ActorRequest,
    service: EngineControlService = Depends(get_engine_control_service),
) -> dict:
    return service.kill_switch(actor_role=payload.actor_role)


@router.post("/ai-kill-switch")
async def engine_ai_kill_switch(
    payload: ActorRequest,
    service: EngineControlService = Depends(get_engine_control_service),
) -> dict:
    return service.ai_kill_switch(actor_role=payload.actor_role)


@router.post("/reset-kill-switch")
async def engine_reset_kill_switch(
    payload: ActorRequest,
    service: EngineControlService = Depends(get_engine_control_service),
) -> dict:
    return service.reset_kill_switch(actor_role=payload.actor_role)
