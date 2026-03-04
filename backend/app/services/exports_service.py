from __future__ import annotations

import csv
import io
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.trading import Position, Order, Trade


async def export_positions_csv(db: AsyncSession, workspace_id) -> str:
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["id", "symbol", "side", "qty", "entry_price", "mark_price", "unrealized_pnl", "updated_at"])
    rows = (await db.execute(select(Position).where(Position.workspace_id == workspace_id, Position.is_open.is_(True)))).scalars().all()
    for p in rows:
        w.writerow([p.id, p.symbol, p.side, p.qty, p.entry_price, p.mark_price, p.unrealized_pnl, p.updated_at])
    return out.getvalue()


async def export_orders_csv(db: AsyncSession, workspace_id) -> str:
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["id", "symbol", "type", "side", "price", "qty", "filled", "status", "created_at"])
    rows = (await db.execute(select(Order).where(Order.workspace_id == workspace_id))).scalars().all()
    for o in rows:
        w.writerow([o.id, o.symbol, o.type, o.side, o.price, o.qty, o.filled, o.status, o.created_at])
    return out.getvalue()


async def export_trades_csv(db: AsyncSession, workspace_id) -> str:
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["id", "time", "symbol", "side", "price", "qty", "fee_asset", "fee_amount", "bot_id"])
    rows = (await db.execute(select(Trade).where(Trade.workspace_id == workspace_id).order_by(Trade.time.desc()).limit(5000))).scalars().all()
    for t in rows:
        w.writerow([t.id, t.time, t.symbol, t.side, t.price, t.qty, t.fee_asset, t.fee_amount, t.bot_id])
    return out.getvalue()


async def export_basic_monthly_pdf(db: AsyncSession, workspace_id, year: int, month: int) -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setTitle("Monthly Statement")

    c.drawString(50, 800, f"Monthly Statement — Workspace {workspace_id}")
    c.drawString(50, 780, f"Month: {year:04d}-{month:02d}")
    c.drawString(50, 760, f"Generated: {datetime.utcnow().isoformat()}Z")

    c.drawString(50, 730, "Recent trades (top 50):")
    trades = (await db.execute(
        select(Trade).where(Trade.workspace_id == workspace_id).order_by(Trade.time.desc()).limit(50)
    )).scalars().all()

    y = 710
    for t in trades:
        line = f"{t.time.isoformat()}  {t.symbol}  {t.side}  qty={float(t.qty):g}  price={float(t.price):g}"
        c.drawString(50, y, line[:110])
        y -= 12
        if y < 60:
            c.showPage()
            y = 800

    c.showPage()
    c.save()
    return buf.getvalue()
