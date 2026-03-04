from datetime import datetime, timezone
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.api.deps import get_bot_service
from app.main import app


class FakeBotService:
    def _sample(self):
        return SimpleNamespace(
            id='bot-1',
            name='Bot 1',
            status='running',
            enabled=True,
            exchange_name='binance',
            symbols_json=['BTC/USDT'],
            signal_sources_json=['tradingview', 'ai'],
            min_confidence=0.6,
            execution_mode='paper',
            order_type='market',
            order_notional_usd=100.0,
            last_error=None,
            last_seen_at=datetime.now(timezone.utc),
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )

    async def create(self, payload):
        return self._sample()

    async def list(self):
        return [self._sample()]

    async def get(self, bot_id: str):
        return self._sample()

    async def update(self, bot_id: str, payload):
        return self._sample()

    async def start(self, bot_id: str):
        return self._sample()

    async def stop(self, bot_id: str):
        bot = self._sample()
        bot.status = 'stopped'
        return bot


def test_bots_endpoints() -> None:
    app.dependency_overrides[get_bot_service] = lambda: FakeBotService()
    client = TestClient(app)

    create_response = client.post(
        '/api/v1/bots',
        json={
            'name': 'Bot 1',
            'enabled': True,
            'exchange_name': 'binance',
            'symbols': ['BTC/USDT'],
            'signal_sources': ['tradingview', 'ai'],
            'min_confidence': 0.5,
            'execution_mode': 'paper',
            'order_type': 'market',
            'order_notional_usd': 100,
        },
    )
    assert create_response.status_code == 201

    assert client.get('/api/v1/bots').status_code == 200
    assert client.get('/api/v1/bots/bot-1').status_code == 200
    assert client.patch('/api/v1/bots/bot-1', json={'name': 'Updated Bot'}).status_code == 200
    assert client.post('/api/v1/bots/bot-1/start').status_code == 200
    stop_response = client.post('/api/v1/bots/bot-1/stop')
    assert stop_response.status_code == 200
    assert stop_response.json()['status'] == 'stopped'

    app.dependency_overrides.clear()
