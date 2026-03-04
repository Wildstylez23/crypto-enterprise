"""trading execution core

Revision ID: 0002_trading_execution_core
Revises: 0001_initial
Create Date: 2026-03-03
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0002_trading_execution_core"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "orders",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("bot_id", sa.String(length=36), nullable=True),
        sa.Column("symbol", sa.String(length=40), nullable=False),
        sa.Column("exchange_name", sa.String(length=40), nullable=False),
        sa.Column("side", sa.String(length=10), nullable=False),
        sa.Column("order_type", sa.String(length=20), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("execution_mode", sa.String(length=20), nullable=False),
        sa.Column("quantity", sa.Float(), nullable=False),
        sa.Column("requested_price", sa.Float(), nullable=False),
        sa.Column("limit_price", sa.Float(), nullable=True),
        sa.Column("stop_price", sa.Float(), nullable=True),
        sa.Column("filled_quantity", sa.Float(), nullable=False),
        sa.Column("filled_price", sa.Float(), nullable=True),
        sa.Column("exchange_order_id", sa.String(length=120), nullable=True),
        sa.Column("risk_snapshot", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("compliance_snapshot", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("metadata_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_orders_status_created_at", "orders", ["status", "created_at"])
    op.create_index("ix_orders_symbol_created_at", "orders", ["symbol", "created_at"])

    op.create_table(
        "order_events",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("order_id", sa.String(length=36), nullable=False),
        sa.Column("event_type", sa.String(length=40), nullable=False),
        sa.Column("payload_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_order_events_order_id_created_at", "order_events", ["order_id", "created_at"])

    op.create_table(
        "bots",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("exchange_name", sa.String(length=40), nullable=False),
        sa.Column("symbols_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("signal_sources_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("min_confidence", sa.Float(), nullable=False),
        sa.Column("execution_mode", sa.String(length=20), nullable=False),
        sa.Column("order_type", sa.String(length=20), nullable=False),
        sa.Column("order_notional_usd", sa.Float(), nullable=False),
        sa.Column("last_error", sa.Text(), nullable=True),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_bots_enabled_status", "bots", ["enabled", "status"])

    op.add_column("trades", sa.Column("order_id", sa.String(length=36), nullable=True))
    op.add_column("trades", sa.Column("bot_id", sa.String(length=36), nullable=True))
    op.add_column("trades", sa.Column("execution_mode", sa.String(length=20), nullable=True))
    op.add_column("trades", sa.Column("exchange_name", sa.String(length=40), nullable=True))


def downgrade() -> None:
    op.drop_column("trades", "exchange_name")
    op.drop_column("trades", "execution_mode")
    op.drop_column("trades", "bot_id")
    op.drop_column("trades", "order_id")

    op.drop_index("ix_bots_enabled_status", table_name="bots")
    op.drop_table("bots")

    op.drop_index("ix_order_events_order_id_created_at", table_name="order_events")
    op.drop_table("order_events")

    op.drop_index("ix_orders_symbol_created_at", table_name="orders")
    op.drop_index("ix_orders_status_created_at", table_name="orders")
    op.drop_table("orders")
