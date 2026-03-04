from __future__ import annotations

from datetime import datetime, timezone

import structlog
from redis.asyncio import Redis
from sqlalchemy import desc, select

from app.core.db import async_session_factory
from app.core.errors import AppError
from app.domain.trading.enums import BotStatus
from app.infrastructure.database.models import Bot
from app.realtime.manager import WebSocketManager
from app.schemas.bots import BotCreateRequest, BotUpdateRequest

logger = structlog.get_logger(__name__)


class BotService:
    def __init__(self, ws_manager: WebSocketManager, redis_client: Redis | None = None) -> None:
        self.ws_manager = ws_manager
        self.redis_client = redis_client

    async def create(self, payload: BotCreateRequest) -> Bot:
        async with async_session_factory() as session:
            bot = Bot(
                name=payload.name,
                status=BotStatus.IDLE.value,
                enabled=payload.enabled,
                exchange_name=payload.exchange_name.lower(),
                symbols_json=[symbol.upper() for symbol in payload.symbols],
                signal_sources_json=[source.lower() for source in payload.signal_sources],
                min_confidence=payload.min_confidence,
                execution_mode=payload.execution_mode.lower(),
                order_type=payload.order_type.lower(),
                order_notional_usd=payload.order_notional_usd,
                last_error=None,
                last_seen_at=datetime.now(timezone.utc),
            )
            session.add(bot)
            await session.commit()
            await session.refresh(bot)

        await self._publish(bot)
        logger.info("bot_created", bot_id=bot.id, name=bot.name)
        return bot

    async def list(self, limit: int = 100) -> list[Bot]:
        async with async_session_factory() as session:
            result = await session.execute(select(Bot).order_by(desc(Bot.created_at)).limit(limit))
            return list(result.scalars().all())

    async def get(self, bot_id: str) -> Bot | None:
        async with async_session_factory() as session:
            return await session.get(Bot, bot_id)

    async def update(self, bot_id: str, payload: BotUpdateRequest) -> Bot:
        async with async_session_factory() as session:
            bot = await session.get(Bot, bot_id)
            if bot is None:
                raise AppError("Bot not found.", status_code=404)

            data = payload.model_dump(exclude_unset=True)
            for key, value in data.items():
                if key == "symbols" and value is not None:
                    bot.symbols_json = [item.upper() for item in value]
                elif key == "signal_sources" and value is not None:
                    bot.signal_sources_json = [item.lower() for item in value]
                elif key == "exchange_name" and value is not None:
                    bot.exchange_name = value.lower()
                elif value is not None:
                    setattr(bot, key, value)

            bot.last_seen_at = datetime.now(timezone.utc)
            await session.commit()
            await session.refresh(bot)

        await self._publish(bot)
        logger.info("bot_updated", bot_id=bot.id)
        return bot

    async def start(self, bot_id: str) -> Bot:
        return await self._set_status(bot_id, BotStatus.RUNNING.value)

    async def stop(self, bot_id: str) -> Bot:
        return await self._set_status(bot_id, BotStatus.STOPPED.value)

    async def running_bots(self) -> list[Bot]:
        async with async_session_factory() as session:
            result = await session.execute(
                select(Bot).where(Bot.enabled.is_(True)).where(Bot.status == BotStatus.RUNNING.value)
            )
            return list(result.scalars().all())

    async def mark_error(self, bot_id: str, error: str) -> None:
        async with async_session_factory() as session:
            bot = await session.get(Bot, bot_id)
            if bot is None:
                return
            bot.status = BotStatus.ERROR.value
            bot.last_error = error
            bot.last_seen_at = datetime.now(timezone.utc)
            await session.commit()
            await session.refresh(bot)

        await self._publish(bot)

    async def touch(self, bot_id: str) -> None:
        async with async_session_factory() as session:
            bot = await session.get(Bot, bot_id)
            if bot is None:
                return
            bot.last_seen_at = datetime.now(timezone.utc)
            await session.commit()
            await session.refresh(bot)
        await self._publish(bot)

    async def _set_status(self, bot_id: str, status: str) -> Bot:
        async with async_session_factory() as session:
            bot = await session.get(Bot, bot_id)
            if bot is None:
                raise AppError("Bot not found.", status_code=404)
            bot.status = status
            bot.last_error = None
            bot.last_seen_at = datetime.now(timezone.utc)
            await session.commit()
            await session.refresh(bot)

        await self._publish(bot)
        logger.info("bot_status_changed", bot_id=bot.id, status=status)
        return bot

    async def _publish(self, bot: Bot) -> None:
        payload = {
            "channel": "bots",
            "bot_id": bot.id,
            "status": bot.status,
            "enabled": bot.enabled,
            "exchange_name": bot.exchange_name,
        }
        await self.ws_manager.broadcast_json("bots", payload)
        if self.redis_client is not None:
            await self.redis_client.publish("bots", str(payload))
