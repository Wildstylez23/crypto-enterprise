from fastapi.testclient import TestClient

from app.main import app


def test_health() -> None:
    c = TestClient(app)
    r = c.get("/api/system/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
