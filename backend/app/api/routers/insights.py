from __future__ import annotations

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import db_session, get_current_user, get_workspace_context, require_role
from app.models.alerts import Insight, Task
from app.schemas.insights import InsightRow, TaskRow

router = APIRouter(prefix="/api/insights", tags=["insights"])


@router.get("", response_model=list[InsightRow], dependencies=[Depends(require_role({"admin", "trader", "viewer"}))])
async def list_insights(workspace_id=Depends(get_workspace_context), db: AsyncSession = Depends(db_session)) -> list[InsightRow]:
    rows = (await db.execute(select(Insight).where(Insight.workspace_id == workspace_id).order_by(Insight.created_at.desc()).limit(50))).scalars().all()
    return [
        InsightRow(
            id=i.id,
            kind=i.kind,
            severity=i.severity,
            title=i.title,
            summary=i.summary,
            recommended_action=i.recommended_action,
            created_at=i.created_at,
        )
        for i in rows
    ]


@router.get("/tasks", response_model=list[TaskRow], dependencies=[Depends(require_role({"admin", "trader", "viewer"}))])
async def list_tasks(workspace_id=Depends(get_workspace_context), db: AsyncSession = Depends(db_session)) -> list[TaskRow]:
    rows = (await db.execute(select(Task).where(Task.workspace_id == workspace_id).order_by(Task.created_at.desc()).limit(50))).scalars().all()
    return [TaskRow(id=t.id, status=t.status, title=t.title, description=t.description, created_at=t.created_at) for t in rows]


@router.delete("/{insight_id}", dependencies=[Depends(require_role({"admin", "trader"}))])
async def dismiss_insight(insight_id: uuid.UUID, workspace_id=Depends(get_workspace_context), db: AsyncSession = Depends(db_session)) -> dict:
    await db.execute(delete(Insight).where(Insight.workspace_id == workspace_id, Insight.id == insight_id))
    await db.commit()
    return {"ok": True}
