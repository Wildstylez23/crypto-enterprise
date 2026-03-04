from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import (
    get_aml_provider,
    get_mev_service,
    get_nav_service,
    get_por_service,
    get_prime_broker_client,
    get_risk_anomaly_service,
)
from app.ai.services.anomaly_service import RiskAnomalyService
from app.application.services.nav_service import NavService
from app.infrastructure.aml_kyc.provider import AMLKYCProvider
from app.infrastructure.chain.mev_executor import CrossChainMEVExecutor
from app.infrastructure.chain.proof_of_reserves import ProofOfReservesService
from app.infrastructure.prime_broker.client import PrimeBrokerClient
from app.schemas.system import CapabilityResponse, NavSnapshotResponse

router = APIRouter(prefix="/system", tags=["system"])


@router.get("/capabilities", response_model=CapabilityResponse)
async def capabilities(
    pb: PrimeBrokerClient = Depends(get_prime_broker_client),
    aml: AMLKYCProvider = Depends(get_aml_provider),
) -> CapabilityResponse:
    pb_health = await pb.healthcheck()
    aml_health = await aml.screen_wallet("0x0000000000000000000000000000000000000000")
    return CapabilityResponse(
        core=[
            "fastapi",
            "pytorch",
            "freqtrade-shell",
            "tradingview-alerts",
            "orders",
            "bots",
            "postgresql",
            "redis",
            "websockets",
        ],
        extensions={
            "prime_broker": pb_health["status"],
            "fix_gateway": "scaffold",
            "compliance_monitoring": "scaffold",
            "aml_kyc": aml_health["status"],
            "proof_of_reserves": "scaffold",
            "risk_anomaly_detection": "enabled",
            "cross_chain_mev": "scaffold",
        },
        flags={
            "paper_safe_defaults": True,
            "live_execution_disabled": True,
        },
    )


@router.get("/nav", response_model=NavSnapshotResponse)
async def nav_snapshot(service: NavService = Depends(get_nav_service)) -> NavSnapshotResponse:
    return NavSnapshotResponse.model_validate(await service.snapshot())


@router.get("/institutional")
async def institutional_overview(
    anomaly_service: RiskAnomalyService = Depends(get_risk_anomaly_service),
    por_service: ProofOfReservesService = Depends(get_por_service),
    mev_service: CrossChainMEVExecutor = Depends(get_mev_service),
) -> dict:
    anomaly = anomaly_service.evaluate([0.2, 0.25, 0.23, 0.9])
    por_snapshot = por_service.create_snapshot({"BTC": 1.25, "USDT": 250000.0})
    mev_preview = await mev_service.simulate_bundle(["ethereum", "arbitrum"], expected_edge=12.5)
    return {
        "risk_anomaly": anomaly,
        "proof_of_reserves": por_snapshot,
        "mev_preview": mev_preview,
    }
