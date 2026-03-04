from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import ExchangeStatus, OrderStatus, Side


NUM = Numeric(38, 18)


class ExchangeAccount(Base):
    __tablename__ = "exchange_accounts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)

    exchange_id: Mapped[str] = mapped_column(String(64), nullable=False)
    account_label: Mapped[str] = mapped_column(String(128), nullable=False)

    permissions: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default=ExchangeStatus.healthy.value, nullable=False)

    last_sync: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    latency_ms_avg: Mapped[int | None] = mapped_column(nullable=True)
    error_rate_24h: Mapped[float | None] = mapped_column(nullable=True)
    rate_limit_usage: Mapped[float | None] = mapped_column(nullable=True)
    api_key_rotated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    balances: Mapped[list["Balance"]] = relationship(back_populates="exchange_account", cascade="all, delete-orphan")


class Balance(Base):
    __tablename__ = "balances"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    exchange_account_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("exchange_accounts.id"), nullable=False)

    asset: Mapped[str] = mapped_column(String(32), nullable=False)
    free: Mapped[float] = mapped_column(NUM, default=0, nullable=False)
    locked: Mapped[float] = mapped_column(NUM, default=0, nullable=False)
    total: Mapped[float] = mapped_column(NUM, default=0, nullable=False)

    value_usd: Mapped[float] = mapped_column(NUM, default=0, nullable=False)
    value_eur: Mapped[float] = mapped_column(NUM, default=0, nullable=False)

    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    exchange_account: Mapped[ExchangeAccount] = relationship(back_populates="balances")


class Position(Base):
    __tablename__ = "positions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    exchange_account_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("exchange_accounts.id"), nullable=False)

    symbol: Mapped[str] = mapped_column(String(48), nullable=False)
    side: Mapped[str] = mapped_column(String(16), nullable=False)  # long/short
    qty: Mapped[float] = mapped_column(NUM, nullable=False)
    entry_price: Mapped[float] = mapped_column(NUM, nullable=False)
    mark_price: Mapped[float] = mapped_column(NUM, nullable=False)

    unrealized_pnl: Mapped[float] = mapped_column(NUM, default=0, nullable=False)
    realized_pnl_range: Mapped[float] = mapped_column(NUM, default=0, nullable=False)

    leverage: Mapped[float | None] = mapped_column(NUM, nullable=True)
    margin_mode: Mapped[str | None] = mapped_column(String(32), nullable=True)
    liq_price: Mapped[float | None] = mapped_column(NUM, nullable=True)

    stop_price: Mapped[float | None] = mapped_column(NUM, nullable=True)
    take_profit_price: Mapped[float | None] = mapped_column(NUM, nullable=True)

    linked_bot_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("bots.id"), nullable=True)

    is_open: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    exchange_account_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("exchange_accounts.id"), nullable=False)

    symbol: Mapped[str] = mapped_column(String(48), nullable=False)
    type: Mapped[str] = mapped_column(String(24), nullable=False)  # market/limit/stop/OCO...
    side: Mapped[str] = mapped_column(String(8), nullable=False)  # buy/sell
    price: Mapped[float | None] = mapped_column(NUM, nullable=True)
    qty: Mapped[float] = mapped_column(NUM, nullable=False)
    filled: Mapped[float] = mapped_column(NUM, default=0, nullable=False)

    status: Mapped[str] = mapped_column(String(16), default=OrderStatus.open.value, nullable=False)

    reduce_only: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    tif: Mapped[str | None] = mapped_column(String(16), nullable=True)

    bot_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("bots.id"), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class Trade(Base):
    __tablename__ = "trades"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    exchange_account_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("exchange_accounts.id"), nullable=False)

    time: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    symbol: Mapped[str] = mapped_column(String(48), nullable=False)
    side: Mapped[str] = mapped_column(String(8), nullable=False)
    price: Mapped[float] = mapped_column(NUM, nullable=False)
    qty: Mapped[float] = mapped_column(NUM, nullable=False)
    fee_asset: Mapped[str | None] = mapped_column(String(16), nullable=True)
    fee_amount: Mapped[float | None] = mapped_column(NUM, nullable=True)

    order_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=True)
    bot_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("bots.id"), nullable=True)


class PortfolioSnapshot(Base):
    __tablename__ = "portfolio_snapshots"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)

    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    total_value_usd: Mapped[float] = mapped_column(NUM, default=0, nullable=False)
    total_value_eur: Mapped[float] = mapped_column(NUM, default=0, nullable=False)

    deposits: Mapped[float] = mapped_column(NUM, default=0, nullable=False)
    withdrawals: Mapped[float] = mapped_column(NUM, default=0, nullable=False)

    realized_pnl: Mapped[float] = mapped_column(NUM, default=0, nullable=False)
    unrealized_pnl: Mapped[float] = mapped_column(NUM, default=0, nullable=False)
    fees_paid: Mapped[float] = mapped_column(NUM, default=0, nullable=False)

    slippage_avg: Mapped[float] = mapped_column(NUM, default=0, nullable=False)
    slippage_p95: Mapped[float] = mapped_column(NUM, default=0, nullable=False)

    margin_usage: Mapped[float] = mapped_column(NUM, default=0, nullable=False)
    gross_exposure: Mapped[float] = mapped_column(NUM, default=0, nullable=False)
    net_exposure: Mapped[float] = mapped_column(NUM, default=0, nullable=False)

    metadata: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
