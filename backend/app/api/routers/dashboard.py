from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import db_session, require_role, get_workspace_context
from app.schemas.dashboard import (
    DashboardKPIResponse,
    DrawdownPoint,
    DrawdownResponse,
    EquityCurveResponse,
    ExposureResponse,
    PnLBreakdownResponse,
)
from app.services.dashboard_service import build_kpis, drawdown_series, equity_curve, exposure_by_asset, pnl_breakdown

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


def _parse_dt(s: str) -> datetime:
    # expects ISO8601
    dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


@router.get("/kpis", response_model=DashboardKPIResponse, dependencies=[Depends(require_role({"admin", "trader", "viewer"}))])
async def kpis(
    workspace_id=Depends(get_workspace_context),
    db: AsyncSession = Depends(db_session),
    currency: str = Query("USD"),
    from_ts: str = Query(...),
    to_ts: str = Query(...),
) -> DashboardKPIResponse:
    f = _parse_dt(from_ts)
    t = _parse_dt(to_ts)
    k = await build_kpis(db, workspace_id, f, t, currency)
    return DashboardKPIResponse(currency=currency.upper(), from_ts=f, to_ts=t, kpis=k)


@router.get("/equity-curve", response_model=EquityCurveResponse, dependencies=[Depends(require_role({"admin", "trader", "viewer"}))])
async def equity(
    workspace_id=Depends(get_workspace_context),
    db: AsyncSession = Depends(db_session),
    currency: str = Query("USD"),
    from_ts: str = Query(...),
    to_ts: str = Query(...),
) -> EquityCurveResponse:
    f = _parse_dt(from_ts)
    t = _parse_dt(to_ts)
    pts = await equity_curve(db, workspace_id, f, t, currency)
    return EquityCurveResponse(currency=currency.upper(), points=pts)


@router.get("/pnl-breakdown", response_model=PnLBreakdownResponse, dependencies=[Depends(require_role({"admin", "trader", "viewer"}))])
async def pnl(
    workspace_id=Depends(get_workspace_context),
    db: AsyncSession = Depends(db_session),
    mode: str = Query("by_bot"),
) -> PnLBreakdownResponse:
    items = await pnl_breakdown(db, workspace_id, mode)
    return PnLBreakdownResponse(mode=mode, items=items)


@router.get("/exposure-by-asset", response_model=ExposureResponse, dependencies=[Depends(require_role({"admin", "trader", "viewer"}))])
async def exposure(
    workspace_id=Depends(get_workspace_context),
    db: AsyncSession = Depends(db_session),
) -> ExposureResponse:
    items = await exposure_by_asset(db, workspace_id)
    return ExposureResponse(items=items)


@router.get("/drawdown", response_model=DrawdownResponse, dependencies=[Depends(require_role({"admin", "trader", "viewer"}))])
async def drawdown(
    workspace_id=Depends(get_workspace_context),
    db: AsyncSession = Depends(db_session),
    currency: str = Query("USD"),
    from_ts: str = Query(...),
    to_ts: str = Query(...),
) -> DrawdownResponse:
    f = _parse_dt(from_ts)
    t = _parse_dt(to_ts)
    pts = await drawdown_series(db, workspace_id, f, t, currency)
    return DrawdownResponse(
        currency=currency.upper(),
        points=[DrawdownPoint(ts=_parse_dt(p["ts"]), equity=p["equity"], drawdown=p["drawdown"]) for p in pts],
    )
