from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from app.application.services.bot_worker_service import BotWorkerService


class FakeRedis:
    def __init__(self) -> None:
        self.keys: set[str] = set()

    async def set(self, key: str, value: str, ex: int | None = None, nx: bool = False):
        if nx and key in self.keys:
            return False
        self.keys.add(key)
        return True


class FakeBotService:
    def __init__(self) -> None:
        self.touch_calls = 0
        self.error_calls = 0

    async def running_bots(self):
        return [
            SimpleNamespace(
                id='bot-1',
                signal_sources_json=['tradingview', 'ai'],
                symbols_json=['BTC/USDT'],
                min_confidence=0.5,
                order_notional_usd=100.0,
                exchange_name='binance',
                order_type='market',
                execution_mode='paper',
                status='running',
                last_seen_at=datetime.now(timezone.utc),
            )
        ]

    async def touch(self, bot_id: str):
        self.touch_calls += 1

    async def mark_error(self, bot_id: str, error: str):
        self.error_calls += 1


class FakeOrderService:
    def __init__(self) -> None:
        self.calls = 0

    async def create_order(self, payload, source: str = 'manual'):
        self.calls += 1


@pytest.mark.asyncio
async def test_worker_dispatch_is_idempotent_per_bot_and_signal() -> None:
    redis_client = FakeRedis()
    bot_service = FakeBotService()
    order_service = FakeOrderService()
    worker = BotWorkerService(redis_client=redis_client, bot_service=bot_service, order_service=order_service)

    values = {
        'data': '{"signal_id": "sig-1", "source": "tradingview", "symbol": "BTC/USDT", "direction": "buy", "confidence": 0.8, "price": 50000, "metadata": {}}'
    }
    await worker._process_message('1-0', values)
    await worker._process_message('1-1', values)

    assert order_service.calls == 1
    assert bot_service.touch_calls == 1
    assert bot_service.error_calls == 0
