from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_inference_service, get_signal_service
from app.ai.services.inference_service import InferenceService
from app.application.services.signal_service import SignalService
from app.schemas.signals import (
    AISignalIngestRequest,
    SignalEnqueueResponse,
    SignalRequest,
    SignalResponse,
    TradingViewSignalIngestRequest,
)

router = APIRouter(prefix="/signals", tags=["signals"])


@router.post("/score", response_model=SignalResponse)
async def score_signal(
    payload: SignalRequest,
    service: InferenceService = Depends(get_inference_service),
) -> SignalResponse:
    scored = service.score(symbol=payload.symbol, features=payload.features)
    return SignalResponse.model_validate(scored)


@router.post("/tradingview", response_model=SignalEnqueueResponse, status_code=202)
async def ingest_tradingview_signal(
    payload: TradingViewSignalIngestRequest,
    service: SignalService = Depends(get_signal_service),
) -> SignalEnqueueResponse:
    return await service.ingest_tradingview(payload)


@router.post("/ai", response_model=SignalEnqueueResponse, status_code=202)
async def ingest_ai_signal(
    payload: AISignalIngestRequest,
    service: SignalService = Depends(get_signal_service),
) -> SignalEnqueueResponse:
    return await service.ingest_ai(payload)
