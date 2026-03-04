import pytest

from app.core.errors import AppError
from app.exchange.ccxt_execution_adapter import CcxtExecutionAdapter


@pytest.mark.asyncio
async def test_live_stop_orders_are_rejected() -> None:
    adapter = CcxtExecutionAdapter()
    with pytest.raises(AppError) as exc:
        await adapter.place_order(
            exchange_name='binance',
            symbol='BTC/USDT',
            side='buy',
            order_type='stop',
            quantity=1.0,
            requested_price=100.0,
            limit_price=None,
            stop_price=101.0,
        )
    assert 'unsupported_order_type' in exc.value.message


@pytest.mark.asyncio
async def test_live_missing_credentials_rejected() -> None:
    adapter = CcxtExecutionAdapter()
    with pytest.raises(AppError) as exc:
        await adapter.place_order(
            exchange_name='binance',
            symbol='BTC/USDT',
            side='buy',
            order_type='market',
            quantity=1.0,
            requested_price=100.0,
            limit_price=None,
            stop_price=None,
        )
    assert 'Missing credentials' in exc.value.message
