from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.trading import PortfolioSnapshot, Position, Order, Trade
from app.models.bots import Bot
from app.schemas.dashboard import KPI


def _fmt_delta(delta: float, currency: str) -> str:
    sign = "+" if delta >= 0 else ""
    sym = "$" if currency.upper() == "USD" else "€"
    return f"{sign}{sym}{delta:,.2f}"


def _fmt_pct(p: float) -> str:
    sign = "+" if p >= 0 else ""
    return f"{sign}{p:.2f}%"


async def build_kpis(
    db: AsyncSession,
    workspace_id,
    from_ts: datetime,
    to_ts: datetime,
    currency: str,
) -> list[KPI]:
    currency = currency.upper()
    value_col = PortfolioSnapshot.total_value_usd if currency == "USD" else PortfolioSnapshot.total_value_eur

    latest_q = (
        select(PortfolioSnapshot)
        .where(PortfolioSnapshot.workspace_id == workspace_id, PortfolioSnapshot.ts <= to_ts)
        .order_by(PortfolioSnapshot.ts.desc())
        .limit(1)
    )
    start_q = (
        select(PortfolioSnapshot)
        .where(PortfolioSnapshot.workspace_id == workspace_id, PortfolioSnapshot.ts >= from_ts)
        .order_by(PortfolioSnapshot.ts.asc())
        .limit(1)
    )

    latest = (await db.execute(latest_q)).scalar_one_or_none()
    start = (await db.execute(start_q)).scalar_one_or_none()

    latest_val = float(getattr(latest, value_col.key)) if latest else 0.0
    start_val = float(getattr(start, value_col.key)) if start else 0.0

    delta_abs = latest_val - start_val
    delta_pct = (delta_abs / start_val * 100.0) if start_val else 0.0

    positions_count = (await db.execute(
        select(func.count()).select_from(Position).where(Position.workspace_id == workspace_id, Position.is_open.is_(True))
    )).scalar_one()

    orders_count = (await db.execute(
        select(func.count()).select_from(Order).where(Order.workspace_id == workspace_id, Order.status == "open")
    )).scalar_one()

    bots_active = (await db.execute(
        select(func.count()).select_from(Bot).where(Bot.workspace_id == workspace_id, Bot.status == "active")
    )).scalar_one()

    bots_total = (await db.execute(
        select(func.count()).select_from(Bot).where(Bot.workspace_id == workspace_id)
    )).scalar_one()

    api_errors_24h = float(latest.metadata.get("api_errors_24h", 0.0)) if latest else 0.0
    heartbeat_ok = float(latest.metadata.get("heartbeat_ok_pct_15m", 100.0)) if latest else 100.0

    fees_range = float(latest.fees_paid) if latest else 0.0
    slippage_p95 = float(latest.slippage_p95) if latest else 0.0
    margin_usage = float(latest.margin_usage) if latest else 0.0

    tooltip = f"Mark-to-market snapshots; FX provider={settings.fx_provider} EURUSD={settings.eurusd_rate}"

    return [
        KPI(
            key="portfolio_value",
            title=f"Portfolio Value ({currency})",
            primary=latest_val,
            secondary=f"{_fmt_delta(delta_abs, currency)} • {_fmt_pct(delta_pct)}",
            tooltip=tooltip,
        ),
        KPI(
            key="open_positions",
            title="Open posities",
            primary=int(positions_count),
            secondary="Drill-down → Posities",
        ),
        KPI(
            key="open_orders",
            title="Open orders",
            primary=int(orders_count),
            secondary="Drill-down → Orders",
        ),
        KPI(
            key="bots_active",
            title="Actieve Bots",
            primary=int(bots_active),
            secondary=f"Totaal: {int(bots_total)}",
        ),
        KPI(
            key="bot_health",
            title="Bot Health",
            primary=f"{heartbeat_ok:.1f}%",
            secondary=f"API errors 24h: {api_errors_24h:.0f}",
            status="ok" if heartbeat_ok >= 95 else "warn",
        ),
        KPI(
            key="risk_margin",
            title="Risk / Margin usage",
            primary=f"{margin_usage:.1f}%",
            secondary="At risk" if margin_usage >= 85 else None,
            status="critical" if margin_usage >= 95 else ("warn" if margin_usage >= 85 else "ok"),
        ),
        KPI(
            key="fees_paid",
            title="Fees paid (range)",
            primary=fees_range,
            secondary="Maker vs taker: see Analytics",
        ),
        KPI(
            key="slippage_p95",
            title="Slippage p95 (range)",
            primary=slippage_p95,
            secondary="Avg/p95 in Analytics",
        ),
    ]


async def equity_curve(db: AsyncSession, workspace_id, from_ts: datetime, to_ts: datetime, currency: str) -> list[dict]:
    currency = currency.upper()
    col = PortfolioSnapshot.total_value_usd if currency == "USD" else PortfolioSnapshot.total_value_eur
    q = (
        select(PortfolioSnapshot.ts, col.label("value"))
        .where(PortfolioSnapshot.workspace_id == workspace_id, PortfolioSnapshot.ts.between(from_ts, to_ts))
        .order_by(PortfolioSnapshot.ts.asc())
    )
    rows = (await db.execute(q)).all()
    return [{"ts": ts.isoformat(), "value": float(v)} for ts, v in rows]


async def exposure_by_asset(db: AsyncSession, workspace_id) -> list[dict]:
    q = (
        select(Position.symbol, func.sum(Position.qty * Position.mark_price).label("gross"))
        .where(Position.workspace_id == workspace_id, Position.is_open.is_(True))
        .group_by(Position.symbol)
        .order_by(func.sum(Position.qty * Position.mark_price).desc())
    )
    rows = (await db.execute(q)).all()
    items: list[dict] = []
    for symbol, gross in rows:
        items.append({"symbol": symbol, "gross": float(gross or 0), "net": float(gross or 0)})
    return items


async def pnl_breakdown(db: AsyncSession, workspace_id, mode: str) -> list[dict]:
    # v1: realized PnL proxy = sum(trade qty*price) per bot (placeholder)
    mode = mode.lower()
    q = (
        select(Trade.bot_id, func.sum(Trade.qty * Trade.price).label("v"))
        .where(Trade.workspace_id == workspace_id)
        .group_by(Trade.bot_id)
        .order_by(func.sum(Trade.qty * Trade.price).desc())
        .limit(10)
    )
    rows = (await db.execute(q)).all()
    out: list[dict] = []
    for bot_id, v in rows:
        out.append({"label": str(bot_id) if bot_id else "Unassigned", "value": float(v or 0)})
    if not out:
        out = [{"label": "No data", "value": 0.0}]
    return out


async def drawdown_series(db: AsyncSession, workspace_id, from_ts: datetime, to_ts: datetime, currency: str) -> list[dict]:
    points = await equity_curve(db, workspace_id, from_ts, to_ts, currency)
    peak = 0.0
    out: list[dict] = []
    for p in points:
        eq = float(p["value"])
        peak = max(peak, eq)
        dd = ((eq - peak) / peak) if peak else 0.0
        out.append({"ts": p["ts"], "equity": eq, "drawdown": dd})
    return out
