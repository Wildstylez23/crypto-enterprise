import pytest

from app.exchange.paper_adapter import PaperExecutionAdapter


@pytest.mark.asyncio
async def test_paper_market_fill_uses_requested_price() -> None:
    adapter = PaperExecutionAdapter()
    result = await adapter.place_order(
        exchange_name='binance',
        symbol='BTC/USDT',
        side='buy',
        order_type='market',
        quantity=1.0,
        requested_price=100.0,
        limit_price=None,
        stop_price=None,
    )
    assert result.status == 'filled'
    assert result.filled_price == 100.0


@pytest.mark.asyncio
async def test_paper_limit_fill_uses_limit_price() -> None:
    adapter = PaperExecutionAdapter()
    result = await adapter.place_order(
        exchange_name='binance',
        symbol='BTC/USDT',
        side='buy',
        order_type='limit',
        quantity=1.0,
        requested_price=100.0,
        limit_price=95.0,
        stop_price=None,
    )
    assert result.status == 'filled'
    assert result.filled_price == 95.0


@pytest.mark.asyncio
async def test_paper_stop_fill_uses_stop_price() -> None:
    adapter = PaperExecutionAdapter()
    result = await adapter.place_order(
        exchange_name='binance',
        symbol='BTC/USDT',
        side='buy',
        order_type='stop',
        quantity=1.0,
        requested_price=100.0,
        limit_price=None,
        stop_price=105.0,
    )
    assert result.status == 'filled'
    assert result.filled_price == 105.0
