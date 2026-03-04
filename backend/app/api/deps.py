from __future__ import annotations

from fastapi import Request

from app.ai.services.anomaly_service import RiskAnomalyService
from app.ai.services.inference_service import InferenceService
from app.application.services.backtest_service import BacktestService
from app.application.services.bot_service import BotService
from app.application.services.bot_worker_service import BotWorkerService
from app.application.services.compliance_service import ComplianceService
from app.application.services.engine_control_service import EngineControlService
from app.application.services.market_service import MarketService
from app.application.services.nav_service import NavService
from app.application.services.news_service import NewsService
from app.application.services.order_service import OrderService
from app.application.services.platform_data_service import PlatformDataService
from app.application.services.risk_service import RiskService
from app.application.services.signal_service import SignalService
from app.application.services.trade_service import TradeService
from app.infrastructure.aml_kyc.provider import AMLKYCProvider
from app.infrastructure.chain.mev_executor import CrossChainMEVExecutor
from app.infrastructure.chain.proof_of_reserves import ProofOfReservesService
from app.infrastructure.prime_broker.client import PrimeBrokerClient

engine_control_service = EngineControlService()
market_service = MarketService()
news_service = NewsService()
platform_data_service = PlatformDataService()


def get_backtest_service(request: Request) -> BacktestService:
    return BacktestService(ws_manager=request.app.state.ws_manager, redis_client=request.app.state.redis_client)


def get_trade_service() -> TradeService:
    return TradeService()


def get_order_service(request: Request) -> OrderService:
    return OrderService(ws_manager=request.app.state.ws_manager, redis_client=request.app.state.redis_client)


def get_bot_service(request: Request) -> BotService:
    return BotService(ws_manager=request.app.state.ws_manager, redis_client=request.app.state.redis_client)


def get_signal_service(request: Request) -> SignalService:
    return SignalService(
        redis_client=request.app.state.redis_client,
        ws_manager=request.app.state.ws_manager,
        inference_service=InferenceService(),
    )


def get_bot_worker_service(request: Request) -> BotWorkerService:
    bot_service = BotService(ws_manager=request.app.state.ws_manager, redis_client=request.app.state.redis_client)
    order_service = OrderService(ws_manager=request.app.state.ws_manager, redis_client=request.app.state.redis_client)
    return BotWorkerService(
        redis_client=request.app.state.redis_client,
        bot_service=bot_service,
        order_service=order_service,
    )


def get_risk_service() -> RiskService:
    return RiskService()


def get_compliance_service() -> ComplianceService:
    return ComplianceService()


def get_inference_service() -> InferenceService:
    return InferenceService()


def get_nav_service() -> NavService:
    return NavService()


def get_risk_anomaly_service() -> RiskAnomalyService:
    return RiskAnomalyService()


def get_prime_broker_client() -> PrimeBrokerClient:
    return PrimeBrokerClient()


def get_aml_provider() -> AMLKYCProvider:
    return AMLKYCProvider()


def get_por_service() -> ProofOfReservesService:
    return ProofOfReservesService()


def get_mev_service() -> CrossChainMEVExecutor:
    return CrossChainMEVExecutor()


def get_engine_control_service() -> EngineControlService:
    return engine_control_service


def get_market_service() -> MarketService:
    return market_service


def get_news_service() -> NewsService:
    return news_service


def get_platform_data_service() -> PlatformDataService:
    return platform_data_service
