from fastapi.testclient import TestClient

from app.api.deps import get_signal_service
from app.main import app


class FakeSignalService:
    async def ingest_tradingview(self, payload):
        return {'signal_id': 'sig-1', 'queued': True}

    async def ingest_ai(self, payload):
        return {'signal_id': 'sig-2', 'queued': True}


def test_signal_enqueue_endpoints() -> None:
    app.dependency_overrides[get_signal_service] = lambda: FakeSignalService()
    client = TestClient(app)

    tv_response = client.post(
        '/api/v1/signals/tradingview',
        json={
            'symbol': 'BTC/USDT',
            'action': 'buy',
            'price': 50000,
            'strategy': 'tv',
            'timeframe': '1h',
            'confidence': 0.7,
            'payload': {},
        },
    )
    assert tv_response.status_code == 202

    ai_response = client.post(
        '/api/v1/signals/ai',
        json={
            'symbol': 'BTC/USDT',
            'features': [0.1, 0.2, 0.3],
            'confidence_floor': 0.1,
            'payload': {'price': 50000},
        },
    )
    assert ai_response.status_code == 202

    app.dependency_overrides.clear()
