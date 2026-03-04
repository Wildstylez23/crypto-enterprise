from datetime import datetime, timezone
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.api.deps import get_order_service
from app.main import app


class FakeOrderService:
    async def create_order(self, payload, source: str = 'manual'):
        return self._sample(payload)

    async def list_orders(self):
        return [self._sample(None)]

    async def get_order(self, order_id: str):
        return self._sample(None)

    async def cancel_order(self, order_id: str):
        order = self._sample(None)
        order.status = 'canceled'
        return order

    def _sample(self, payload):
        return SimpleNamespace(
            id='order-1',
            bot_id=None,
            symbol='BTC/USDT',
            exchange_name='binance',
            side='buy',
            order_type='market',
            status='filled',
            execution_mode='paper',
            quantity=0.1,
            requested_price=50000.0,
            limit_price=None,
            stop_price=None,
            filled_quantity=0.1,
            filled_price=50000.0,
            exchange_order_id='paper-1',
            risk_snapshot={},
            compliance_snapshot={},
            metadata_json={},
            error_message=None,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )


def test_orders_endpoints() -> None:
    app.dependency_overrides[get_order_service] = lambda: FakeOrderService()
    client = TestClient(app)

    create_response = client.post(
        '/api/v1/orders',
        json={
            'symbol': 'BTC/USDT',
            'exchange_name': 'binance',
            'side': 'buy',
            'order_type': 'market',
            'execution_mode': 'paper',
            'quantity': 0.1,
            'requested_price': 50000,
        },
    )
    assert create_response.status_code == 202

    list_response = client.get('/api/v1/orders')
    assert list_response.status_code == 200
    assert isinstance(list_response.json(), list)

    get_response = client.get('/api/v1/orders/order-1')
    assert get_response.status_code == 200

    cancel_response = client.post('/api/v1/orders/order-1/cancel')
    assert cancel_response.status_code == 200
    assert cancel_response.json()['status'] == 'canceled'

    app.dependency_overrides.clear()
