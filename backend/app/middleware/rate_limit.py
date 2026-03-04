from __future__ import annotations

import time
from dataclasses import dataclass

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse, Response

from app.core.config import settings
from app.infra.redis_client import redis_client


TOKEN_BUCKET_LUA = r"""
local key=KEYS[1]
local capacity=tonumber(ARGV[1])
local refill_rate=tonumber(ARGV[2])
local now=tonumber(ARGV[3])
local requested=tonumber(ARGV[4])

local data=redis.call("HMGET", key, "tokens", "ts")
local tokens=tonumber(data[1])
local ts=tonumber(data[2])

if tokens == nil then tokens = capacity end
if ts == nil then ts = now end

local delta = now - ts
if delta < 0 then delta = 0 end

local refill = delta * refill_rate
tokens = math.min(capacity, tokens + refill)

local allowed = 0
if tokens >= requested then
  allowed = 1
  tokens = tokens - requested
end

redis.call("HMSET", key, "tokens", tokens, "ts", now)
redis.call("EXPIRE", key, math.ceil((capacity / refill_rate) * 2))

return {allowed, tokens, capacity}
"""


@dataclass(frozen=True)
class RateLimitDecision:
    allowed: bool
    remaining: int
    capacity: int


class RateLimiter:
    def __init__(self, capacity_per_minute: int) -> None:
        self.capacity = capacity_per_minute
        self.refill_rate = capacity_per_minute / 60.0  # tokens/sec

    async def allow(self, key: str) -> RateLimitDecision:
        now = int(time.time())
        res = await redis_client.raw.eval(
            TOKEN_BUCKET_LUA,
            1,
            f"ratelimit:{key}",
            self.capacity,
            self.refill_rate,
            now,
            1,
        )
        allowed = bool(int(res[0]))
        remaining = int(float(res[1]))
        capacity = int(res[2])
        return RateLimitDecision(allowed=allowed, remaining=max(0, remaining), capacity=capacity)


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app) -> None:
        super().__init__(app)
        self._limiter = RateLimiter(settings.rate_limit_per_minute)

    async def dispatch(self, request: Request, call_next) -> Response:
        user_key = request.headers.get("x-user-id") or request.client.host
        route_key = f"{request.method}:{request.url.path}"
        decision = await self._limiter.allow(f"{user_key}:{route_key}")

        if not decision.allowed:
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded"},
                headers={
                    "X-RateLimit-Limit": str(decision.capacity),
                    "X-RateLimit-Remaining": str(decision.remaining),
                },
            )

        resp: Response = await call_next(request)
        resp.headers["X-RateLimit-Limit"] = str(decision.capacity)
        resp.headers["X-RateLimit-Remaining"] = str(decision.remaining)
        return resp
