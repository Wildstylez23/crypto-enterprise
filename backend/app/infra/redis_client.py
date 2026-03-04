from __future__ import annotations

import json
from typing import Any

import redis.asyncio as redis

from app.core.config import settings


class RedisClient:
    def __init__(self) -> None:
        self._redis = redis.from_url(settings.redis_url, encoding="utf-8", decode_responses=True)

    @property
    def raw(self) -> redis.Redis:
        return self._redis

    async def get_json(self, key: str) -> Any | None:
        v = await self._redis.get(key)
        if v is None:
            return None
        return json.loads(v)

    async def set_json(self, key: str, value: Any, ttl_seconds: int) -> None:
        await self._redis.set(key, json.dumps(value, default=str), ex=ttl_seconds)


redis_client = RedisClient()
