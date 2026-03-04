from __future__ import annotations

import asyncio
import uuid

import structlog
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

from app.api.routers import (
    admin,
    alerts,
    backtests,
    bots,
    charts,
    engine,
    health,
    integrations,
    markets,
    news,
    orders,
    portfolio,
    reports,
    risk_controls,
    signals,
    system,
    trades,
    wallets,
    ws,
)
from app.application.services.bot_service import BotService
from app.application.services.bot_worker_service import BotWorkerService
from app.application.services.order_service import OrderService
from app.core.config import get_settings
from app.core.db import create_all, ping_database
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging
from app.core.redis import close_redis, init_redis
from app.realtime.manager import WebSocketManager

configure_logging()
logger = structlog.get_logger(__name__)


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        docs_url="/docs",
        openapi_url="/openapi.json",
    )

    app.state.ws_manager = WebSocketManager()
    app.state.redis_client = None
    app.state.health_status = {"database": False, "redis": False}
    app.state.bot_worker_stop_event = asyncio.Event()
    app.state.bot_worker_task = None

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def request_context(request: Request, call_next):
        request_id = request.headers.get("x-request-id", str(uuid.uuid4()))
        response = await call_next(request)
        response.headers["x-request-id"] = request_id
        return response

    @app.on_event("startup")
    async def on_startup() -> None:
        try:
            if settings.dev_auto_create_tables:
                await create_all()
            await ping_database()
            app.state.health_status["database"] = True
        except Exception as exc:
            logger.warning("database_startup_failed", error=str(exc))
            if not settings.optional_infra_on_startup:
                raise

        try:
            app.state.redis_client = await init_redis()
            app.state.health_status["redis"] = True
        except Exception as exc:
            logger.warning("redis_startup_failed", error=str(exc))
            if not settings.optional_infra_on_startup:
                raise

        if settings.in_api_bot_worker_enabled and app.state.redis_client is not None:
            worker = BotWorkerService(
                redis_client=app.state.redis_client,
                bot_service=BotService(ws_manager=app.state.ws_manager, redis_client=app.state.redis_client),
                order_service=OrderService(ws_manager=app.state.ws_manager, redis_client=app.state.redis_client),
            )
            app.state.bot_worker_task = asyncio.create_task(worker.run_forever(app.state.bot_worker_stop_event))
            logger.info("in_api_bot_worker_started")

    @app.on_event("shutdown")
    async def on_shutdown() -> None:
        app.state.bot_worker_stop_event.set()
        if app.state.bot_worker_task is not None:
            app.state.bot_worker_task.cancel()
            try:
                await app.state.bot_worker_task
            except asyncio.CancelledError:
                pass
        await close_redis()

    register_exception_handlers(app)

    app.include_router(health.router)
    app.include_router(ws.router)
    app.include_router(backtests.router, prefix=settings.api_v1_prefix)
    app.include_router(trades.router, prefix=settings.api_v1_prefix)
    app.include_router(orders.router, prefix=settings.api_v1_prefix)
    app.include_router(bots.router, prefix=settings.api_v1_prefix)
    app.include_router(signals.router, prefix=settings.api_v1_prefix)
    app.include_router(system.router, prefix=settings.api_v1_prefix)
    app.include_router(integrations.router, prefix=settings.api_v1_prefix)
    app.include_router(engine.router, prefix=settings.api_v1_prefix)
    app.include_router(markets.router, prefix=settings.api_v1_prefix)
    app.include_router(news.router, prefix=settings.api_v1_prefix)
    app.include_router(wallets.router, prefix=settings.api_v1_prefix)
    app.include_router(portfolio.router, prefix=settings.api_v1_prefix)
    app.include_router(risk_controls.router, prefix=settings.api_v1_prefix)
    app.include_router(alerts.router, prefix=settings.api_v1_prefix)
    app.include_router(reports.router, prefix=settings.api_v1_prefix)
    app.include_router(admin.router, prefix=settings.api_v1_prefix)
    app.include_router(charts.router, prefix=settings.api_v1_prefix)

    Instrumentator().instrument(app).expose(app, include_in_schema=False)

    return app


app = create_app()
