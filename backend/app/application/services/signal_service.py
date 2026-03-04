from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone

from redis.asyncio import Redis

from app.ai.services.inference_service import InferenceService
from app.core.config import get_settings
from app.core.errors import AppError
from app.infrastructure.exchange.tradingview_alerts import normalize_alert
from app.realtime.manager import WebSocketManager
from app.schemas.signals import (
    AISignalIngestRequest,
    SignalEnvelope,
    SignalEnqueueResponse,
    TradingViewSignalIngestRequest,
)


class SignalService:
    def __init__(
        self,
        redis_client: Redis | None,
        ws_manager: WebSocketManager,
        inference_service: InferenceService | None = None,
    ) -> None:
        self.settings = get_settings()
        self.redis_client = redis_client
        self.ws_manager = ws_manager
        self.inference_service = inference_service or InferenceService()

    async def ingest_tradingview(self, payload: TradingViewSignalIngestRequest) -> SignalEnqueueResponse:
        normalized = normalize_alert(payload)
        direction = "buy" if normalized["action"] in {"buy", "long"} else "sell"
        envelope = SignalEnvelope(
            signal_id=str(uuid.uuid4()),
            source="tradingview",
            symbol=normalized["symbol"],
            direction=direction,
            confidence=payload.confidence,
            price=normalized["price"],
            metadata={
                "strategy": normalized["strategy"],
                "timeframe": normalized["timeframe"],
                **normalized["payload"],
            },
            created_at=datetime.now(timezone.utc),
        )
        queued = await self.enqueue(envelope)
        return SignalEnqueueResponse(signal_id=envelope.signal_id, queued=queued)

    async def ingest_ai(self, payload: AISignalIngestRequest) -> SignalEnqueueResponse:
        scored = self.inference_service.score(symbol=payload.symbol.upper(), features=payload.features)
        confidence = float(scored["confidence"])
        if confidence < payload.confidence_floor:
            return SignalEnqueueResponse(signal_id=str(uuid.uuid4()), queued=False)

        envelope = SignalEnvelope(
            signal_id=str(uuid.uuid4()),
            source="ai",
            symbol=payload.symbol.upper(),
            direction=str(scored["direction"]),
            confidence=confidence,
            price=float(payload.payload.get("price", 0.0)) or 1.0,
            metadata={"score": float(scored["score"]), **payload.payload},
            created_at=datetime.now(timezone.utc),
        )
        queued = await self.enqueue(envelope)
        return SignalEnqueueResponse(signal_id=envelope.signal_id, queued=queued)

    async def enqueue(self, envelope: SignalEnvelope) -> bool:
        if self.redis_client is None:
            raise AppError("Redis is required for signal queueing.", status_code=503)

        payload = envelope.model_dump()
        payload["created_at"] = envelope.created_at.isoformat()
        stream_payload = {"data": json.dumps(payload)}
        await self.redis_client.xadd(self.settings.redis_signal_stream_key, stream_payload)

        await self.ws_manager.broadcast_json(
            "signals",
            {
                "channel": "signals",
                "signal_id": envelope.signal_id,
                "source": envelope.source,
                "symbol": envelope.symbol,
                "direction": envelope.direction,
                "confidence": envelope.confidence,
                "price": envelope.price,
            },
        )
        await self.redis_client.publish("signals", json.dumps(payload))
        return True
