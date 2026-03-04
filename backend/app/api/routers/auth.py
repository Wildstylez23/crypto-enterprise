from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import db_session, get_current_user, get_workspace_context, require_membership
from app.core.security import create_access_token, verify_password
from app.models.users import User, WorkspaceMembership
from app.schemas.auth import LoginRequest, MeResponse, TokenResponse

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(db_session)) -> TokenResponse:
    res = await db.execute(select(User).where(User.email == payload.email))
    user = res.scalar_one_or_none()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # v1: pick first workspace membership; UI passes X-Workspace-Id anyway
    m = (await db.execute(select(WorkspaceMembership).where(WorkspaceMembership.user_id == user.id))).scalar_one_or_none()
    if m is None:
        raise HTTPException(status_code=403, detail="User has no workspace membership")

    token = create_access_token(
        subject=str(user.id),
        claims={"workspace_id": str(m.workspace_id), "role": m.role},
    )
    return TokenResponse(access_token=token)


@router.get("/me", response_model=MeResponse)
async def me(
    user: User = Depends(get_current_user),
    membership: WorkspaceMembership = Depends(require_membership),
) -> MeResponse:
    return MeResponse(
        user_id=user.id,
        email=user.email,
        workspace_id=membership.workspace_id,
        role=membership.role,
    )
