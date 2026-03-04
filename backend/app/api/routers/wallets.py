from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_platform_data_service
from app.application.services.platform_data_service import PlatformDataService
from app.core.errors import AppError
from app.schemas.platform import (
    DemoWalletCreateRequest,
    ExchangeWalletConnectRequest,
    WalletUpdateRequest,
)

router = APIRouter(prefix="/wallets", tags=["wallets"])


@router.post("/demo", status_code=201)
async def create_demo_wallet(
    payload: DemoWalletCreateRequest,
    service: PlatformDataService = Depends(get_platform_data_service),
) -> dict:
    return service.create_demo_wallet(
        name=payload.name,
        currency=payload.currency,
        start_capital=payload.start_capital,
    )


@router.post("/connect", status_code=201)
async def connect_exchange_wallet(
    payload: ExchangeWalletConnectRequest,
    service: PlatformDataService = Depends(get_platform_data_service),
) -> dict:
    return service.connect_exchange_wallet(
        exchange=payload.exchange,
        account_label=payload.account_label,
        mode=payload.mode,
        api_key=payload.api_key,
        api_secret=payload.api_secret,
        passphrase=payload.passphrase,
        required_for_green=payload.required_for_green,
    )


@router.get("")
async def list_wallets(service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    return service.list_wallets()


@router.patch("/{wallet_id}")
async def update_wallet(
    wallet_id: str,
    payload: WalletUpdateRequest,
    service: PlatformDataService = Depends(get_platform_data_service),
) -> dict:
    updated = service.update_wallet(wallet_id=wallet_id, name=payload.name, currency=payload.currency)
    if updated is None:
        raise AppError("Wallet not found.", status_code=404)
    return updated


@router.post("/{wallet_id}/reset")
async def reset_wallet(wallet_id: str, service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    updated = service.reset_wallet(wallet_id=wallet_id)
    if updated is None:
        raise AppError("Demo wallet not found.", status_code=404)
    return updated


@router.delete("/{wallet_id}")
async def delete_wallet(wallet_id: str, service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    deleted = service.delete_wallet(wallet_id=wallet_id)
    if not deleted:
        raise AppError("Wallet not found.", status_code=404)
    return {"deleted": True}


@router.post("/demo/reset-all")
async def reset_demo_wallets(service: PlatformDataService = Depends(get_platform_data_service)) -> dict:
    return service.reset_demo_wallets()


@router.get("/positions")
async def list_positions(
    wallet_id: str | None = None,
    service: PlatformDataService = Depends(get_platform_data_service),
) -> dict:
    return {"items": service.positions(wallet_id=wallet_id)}
