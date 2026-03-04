from __future__ import annotations

from typing import Optional

from redis.asyncio import Redis

from app.core.config import get_settings

redis_client: Optional[Redis] = None


async def init_redis() -> Redis:
    global redis_client
    if redis_client is None:
        redis_client = Redis.from_url(get_settings().redis_dsn, decode_responses=True)
        await redis_client.ping()
    return redis_client


async def get_redis() -> Optional[Redis]:
    return redis_client


async def close_redis() -> None:
    global redis_client
    if redis_client is not None:
        await redis_client.close()
        redis_client = None
