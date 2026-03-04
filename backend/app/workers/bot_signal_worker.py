from __future__ import annotations

import asyncio

from app.application.services.bot_service import BotService
from app.application.services.bot_worker_service import BotWorkerService
from app.application.services.order_service import OrderService
from app.core.redis import close_redis, init_redis
from app.realtime.manager import WebSocketManager


async def run_worker() -> None:
    redis_client = await init_redis()
    ws_manager = WebSocketManager()
    bot_service = BotService(ws_manager=ws_manager, redis_client=redis_client)
    order_service = OrderService(ws_manager=ws_manager, redis_client=redis_client)
    worker = BotWorkerService(redis_client=redis_client, bot_service=bot_service, order_service=order_service)
    try:
        await worker.run_forever()
    finally:
        await close_redis()


def main() -> None:
    asyncio.run(run_worker())


if __name__ == "__main__":
    main()
