import pytest

from app.application.services.order_service import OrderService
from app.core.errors import AppError


class DummyWSManager:
    async def broadcast_json(self, channel: str, payload: dict) -> None:  # pragma: no cover - helper
        return None


def test_order_service_blocks_live_mode_when_disabled() -> None:
    service = OrderService(ws_manager=DummyWSManager(), redis_client=None)
    service.settings.live_execution_enabled = False

    with pytest.raises(AppError) as exc:
        service._resolve_adapter('live')

    assert 'disabled' in exc.value.message
