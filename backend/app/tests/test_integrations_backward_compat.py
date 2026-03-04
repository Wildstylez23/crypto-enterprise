from datetime import datetime, timezone
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.api.deps import get_order_service, get_trade_service
from app.main import app


class FakeOrderService:
    async def create_order(self, payload, source: str = 'manual'):
        return SimpleNamespace(id='order-1')


class FakeTradeService:
    async def get_by_order_id(self, order_id: str):
        return SimpleNamespace(
            id='trade-1',
            symbol='BTC/USDT',
            side='buy',
            quantity=0.1,
            price=50000.0,
            source='tradingview',
            metadata_json={},
            order_id='order-1',
            bot_id=None,
            execution_mode='paper',
            exchange_name='binance',
            created_at=datetime.now(timezone.utc),
        )


def test_tradingview_integration_shape_preserved() -> None:
    app.dependency_overrides[get_order_service] = lambda: FakeOrderService()
    app.dependency_overrides[get_trade_service] = lambda: FakeTradeService()

    client = TestClient(app)
    response = client.post(
        '/api/v1/integrations/tradingview/alerts',
        json={
            'symbol': 'BTC/USDT',
            'action': 'buy',
            'price': 50000,
            'strategy': 'tv',
            'timeframe': '1h',
            'payload': {'quantity': 0.1},
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body['id'] == 'trade-1'
    assert body['symbol'] == 'BTC/USDT'
    assert body['source'] == 'tradingview'

    app.dependency_overrides.clear()
