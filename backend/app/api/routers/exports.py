from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import db_session, get_workspace_context, require_role
from app.services.exports_service import (
    export_basic_monthly_pdf,
    export_orders_csv,
    export_positions_csv,
    export_trades_csv,
)

router = APIRouter(prefix="/api/exports", tags=["exports"])


@router.get("/positions.csv", dependencies=[Depends(require_role({"admin", "trader", "viewer"}))])
async def positions_csv(workspace_id=Depends(get_workspace_context), db: AsyncSession = Depends(db_session)) -> Response:
    csv_text = await export_positions_csv(db, workspace_id)
    return Response(content=csv_text, media_type="text/csv")


@router.get("/orders.csv", dependencies=[Depends(require_role({"admin", "trader", "viewer"}))])
async def orders_csv(workspace_id=Depends(get_workspace_context), db: AsyncSession = Depends(db_session)) -> Response:
    csv_text = await export_orders_csv(db, workspace_id)
    return Response(content=csv_text, media_type="text/csv")


@router.get("/trades.csv", dependencies=[Depends(require_role({"admin", "trader", "viewer"}))])
async def trades_csv(workspace_id=Depends(get_workspace_context), db: AsyncSession = Depends(db_session)) -> Response:
    csv_text = await export_trades_csv(db, workspace_id)
    return Response(content=csv_text, media_type="text/csv")


@router.get("/monthly.pdf", dependencies=[Depends(require_role({"admin", "trader", "viewer"}))])
async def monthly_pdf(
    workspace_id=Depends(get_workspace_context),
    db: AsyncSession = Depends(db_session),
    year: int = Query(...),
    month: int = Query(...),
) -> Response:
    pdf = await export_basic_monthly_pdf(db, workspace_id, year, month)
    return Response(content=pdf, media_type="application/pdf")
