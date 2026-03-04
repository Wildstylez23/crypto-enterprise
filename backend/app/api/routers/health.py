from __future__ import annotations

from fastapi import APIRouter, Request

router = APIRouter(tags=["health"])


@router.get("/health")
async def health(request: Request) -> dict:
    return {
        "status": "ok",
        "components": request.app.state.health_status,
    }


@router.get("/ready")
async def ready(request: Request) -> dict:
    components = request.app.state.health_status
    healthy = all(components.values())
    return {"status": "ready" if healthy else "degraded", "components": components}
