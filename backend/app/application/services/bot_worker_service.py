from __future__ import annotations

import asyncio
import json
import uuid
from datetime import datetime, timezone
from typing import Any

import structlog
from redis.asyncio import Redis

from app.application.services.bot_service import BotService
from app.application.services.order_service import OrderService
from app.core.config import get_settings
from app.core.errors import AppError
from app.core.metrics import bot_signals_consumed_total, bot_worker_processing_seconds
from app.schemas.orders import OrderCreateRequest

logger = structlog.get_logger(__name__)


class BotWorkerService:
    def __init__(
        self,
        redis_client: Redis | None,
        bot_service: BotService,
        order_service: OrderService,
        consumer_name: str | None = None,
    ) -> None:
        self.settings = get_settings()
        self.redis_client = redis_client
        self.bot_service = bot_service
        self.order_service = order_service
        self.consumer_name = consumer_name or f"consumer-{uuid.uuid4()}"

    async def run_forever(self, stop_event: asyncio.Event | None = None) -> None:
        if self.redis_client is None:
            raise AppError("Redis is required for bot worker.", status_code=503)

        await self.ensure_group()
        poll_ms = max(100, self.settings.bot_worker_poll_ms)

        while True:
            if stop_event is not None and stop_event.is_set():
                return
            await self.consume_once(poll_ms=poll_ms)

    async def ensure_group(self) -> None:
        if self.redis_client is None:
            return
        try:
            await self.redis_client.xgroup_create(
                name=self.settings.redis_signal_stream_key,
                groupname=self.settings.redis_signal_group,
                id="0",
                mkstream=True,
            )
        except Exception as exc:
            if "BUSYGROUP" not in str(exc):
                raise

    async def consume_once(self, poll_ms: int | None = None) -> int:
        if self.redis_client is None:
            raise AppError("Redis is required for bot worker.", status_code=503)

        streams = await self.redis_client.xreadgroup(
            groupname=self.settings.redis_signal_group,
            consumername=self.consumer_name,
            streams={self.settings.redis_signal_stream_key: ">"},
            count=10,
            block=poll_ms or self.settings.bot_worker_poll_ms,
        )
        if not streams:
            return 0

        processed = 0
        for _, messages in streams:
            for stream_id, values in messages:
                try:
                    await self._process_message(stream_id, values)
                except Exception as exc:
                    logger.exception("bot_worker_message_failed", stream_id=stream_id, error=str(exc))
                finally:
                    await self.redis_client.xack(
                        self.settings.redis_signal_stream_key,
                        self.settings.redis_signal_group,
                        stream_id,
                    )
                processed += 1
        return processed

    async def _process_message(self, stream_id: str, values: dict[str, Any]) -> None:
        started = datetime.now(timezone.utc)
        raw = values.get("data")
        if raw is None:
            return
        bot_signals_consumed_total.inc()
        data = json.loads(raw)
        signal_id = str(data.get("signal_id") or stream_id)
        source = str(data.get("source") or "unknown").lower()
        symbol = str(data.get("symbol") or "").upper()
        direction = str(data.get("direction") or "buy").lower()
        confidence = float(data.get("confidence") or 0.0)
        price = float(data.get("price") or 0.0)
        metadata = data.get("metadata") or {}

        bots = await self.bot_service.running_bots()
        for bot in bots:
            if source not in [item.lower() for item in bot.signal_sources_json]:
                continue
            if symbol not in [item.upper() for item in bot.symbols_json]:
                continue
            if confidence < bot.min_confidence:
                continue
            if price <= 0:
                continue

            dedupe_key = f"bot_signal:{bot.id}:{signal_id}"
            claimed = await self.redis_client.set(dedupe_key, "1", ex=3600, nx=True)
            if not claimed:
                continue

            quantity = bot.order_notional_usd / price
            payload = OrderCreateRequest(
                symbol=symbol,
                exchange_name=bot.exchange_name,
                side="buy" if direction in {"buy", "long"} else "sell",
                order_type=bot.order_type,
                execution_mode=bot.execution_mode,
                quantity=quantity,
                requested_price=price,
                limit_price=price if bot.order_type == "limit" else None,
                stop_price=price if bot.order_type == "stop" else None,
                bot_id=bot.id,
                metadata_json={
                    "signal_id": signal_id,
                    "signal_source": source,
                    "signal_confidence": confidence,
                    "signal_metadata": metadata,
                    "worker_processed_at": datetime.now(timezone.utc).isoformat(),
                },
            )
            try:
                await self.order_service.create_order(payload=payload, source=f"bot:{source}")
                await self.bot_service.touch(bot.id)
            except Exception as exc:
                await self.bot_service.mark_error(bot.id, str(exc))

        elapsed = (datetime.now(timezone.utc) - started).total_seconds()
        bot_worker_processing_seconds.observe(elapsed)
