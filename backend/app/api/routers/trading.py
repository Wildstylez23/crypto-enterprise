from __future__ import annotations

import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import db_session, get_workspace_context, require_role
from app.models.trading import Order, Position, Trade
from app.schemas.trading import OrderRow, PositionRow, TradeRow

router = APIRouter(prefix="/api/trading", tags=["trading"])


@router.get("/positions/open", response_model=list[PositionRow], dependencies=[Depends(require_role({"admin", "trader", "viewer"}))])
async def open_positions(workspace_id=Depends(get_workspace_context), db: AsyncSession = Depends(db_session)) -> list[PositionRow]:
    rows = (await db.execute(
        select(Position).where(Position.workspace_id == workspace_id, Position.is_open.is_(True)).order_by(Position.updated_at.desc())
    )).scalars().all()
    return [
        PositionRow(
            id=p.id,
            symbol=p.symbol,
            side=p.side,
            qty=float(p.qty),
            entry_price=float(p.entry_price),
            mark_price=float(p.mark_price),
            unrealized_pnl=float(p.unrealized_pnl),
            leverage=float(p.leverage) if p.leverage is not None else None,
            margin_mode=p.margin_mode,
            liq_price=float(p.liq_price) if p.liq_price is not None else None,
            stop_price=float(p.stop_price) if p.stop_price is not None else None,
            take_profit_price=float(p.take_profit_price) if p.take_profit_price is not None else None,
            bot_id=p.linked_bot_id,
            updated_at=p.updated_at,
        )
        for p in rows
    ]


@router.get("/orders/open", response_model=list[OrderRow], dependencies=[Depends(require_role({"admin", "trader", "viewer"}))])
async def open_orders(workspace_id=Depends(get_workspace_context), db: AsyncSession = Depends(db_session)) -> list[OrderRow]:
    rows = (await db.execute(
        select(Order).where(Order.workspace_id == workspace_id, Order.status == "open").order_by(Order.created_at.desc())
    )).scalars().all()
    return [
        OrderRow(
            id=o.id,
            symbol=o.symbol,
            type=o.type,
            side=o.side,
            price=float(o.price) if o.price is not None else None,
            qty=float(o.qty),
            filled=float(o.filled),
            status=o.status,
            reduce_only=o.reduce_only,
            created_at=o.created_at,
        )
        for o in rows
    ]


@router.get("/trades/recent", response_model=list[TradeRow], dependencies=[Depends(require_role({"admin", "trader", "viewer"}))])
async def recent_trades(workspace_id=Depends(get_workspace_context), db: AsyncSession = Depends(db_session)) -> list[TradeRow]:
    rows = (await db.execute(
        select(Trade).where(Trade.workspace_id == workspace_id).order_by(Trade.time.desc()).limit(500)
    )).scalars().all()
    return [
        TradeRow(
            id=t.id,
            time=t.time,
            symbol=t.symbol,
            side=t.side,
            price=float(t.price),
            qty=float(t.qty),
            fee_asset=t.fee_asset,
            fee_amount=float(t.fee_amount) if t.fee_amount is not None else None,
            bot_id=t.bot_id,
        )
        for t in rows
    ]


@router.post("/orders/{order_id}/cancel", dependencies=[Depends(require_role({"admin", "trader"}))])
async def cancel_order(order_id: uuid.UUID, workspace_id=Depends(get_workspace_context), db: AsyncSession = Depends(db_session)) -> dict:
    # v1: DB-only cancel; in prod wire to exchange adapter + idempotency.
    res = await db.execute(
        update(Order)
        .where(Order.id == order_id, Order.workspace_id == workspace_id)
        .values(status="canceled")
        .returning(Order.id)
    )
    if res.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail="Order not found")
    await db.commit()
    return {"ok": True, "order_id": str(order_id)}


@router.post("/positions/{position_id}/close", dependencies=[Depends(require_role({"admin", "trader"}))])
async def close_position(position_id: uuid.UUID, workspace_id=Depends(get_workspace_context), db: AsyncSession = Depends(db_session)) -> dict:
    # v1: DB-only; prod: exchange market/limit close with confirm + reduce-only option.
    res = await db.execute(
        update(Position)
        .where(Position.id == position_id, Position.workspace_id == workspace_id)
        .values(is_open=False)
        .returning(Position.id)
    )
    if res.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail="Position not found")
    await db.commit()
    return {"ok": True, "position_id": str(position_id)}
