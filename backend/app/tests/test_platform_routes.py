from fastapi.testclient import TestClient

from app.main import app


def test_engine_markets_wallets_alerts_routes() -> None:
    client = TestClient(app)

    engine_status = client.get('/api/v1/engine/status')
    assert engine_status.status_code == 200
    assert 'running' in engine_status.json()

    start_response = client.post('/api/v1/engine/start', json={'actor_role': 'operator'})
    assert start_response.status_code == 200
    assert start_response.json()['running'] is True

    market_response = client.get('/api/v1/markets?limit=5')
    assert market_response.status_code == 200
    assert len(market_response.json()['items']) > 0

    wallet_response = client.post(
        '/api/v1/wallets/demo',
        json={'name': 'Demo Test', 'currency': 'USD', 'start_capital': 1000},
    )
    assert wallet_response.status_code == 201

    alert_response = client.post(
        '/api/v1/alerts',
        json={'name': 'Alert Test', 'status': 'active', 'severity': 'medium', 'condition': 'price > 1'},
    )
    assert alert_response.status_code == 201

    reports_response = client.get('/api/v1/reports')
    assert reports_response.status_code == 200
    assert isinstance(reports_response.json()['items'], list)
