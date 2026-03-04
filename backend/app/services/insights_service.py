from __future__ import annotations

from datetime import datetime, timedelta, timezone

import torch
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alerts import Insight
from app.models.bots import Bot
from app.models.enums import IncidentSeverity
from app.models.trading import ExchangeAccount


def _safe_now() -> datetime:
    return datetime.now(timezone.utc)


def _torch_anomaly_score(xs: list[float]) -> float:
    """
    Minimal PyTorch-based anomaly score (z-score of last point).
    """
    if len(xs) < 5:
        return 0.0
    t = torch.tensor(xs, dtype=torch.float32)
    mu = torch.mean(t[:-1])
    sigma = torch.std(t[:-1]) + 1e-6
    z = (t[-1] - mu) / sigma
    return float(torch.abs(z).item())


async def compute_insights(db: AsyncSession, workspace_id) -> int:
    # v1: re-generate insights (simple) each run
    await db.execute(delete(Insight).where(Insight.workspace_id == workspace_id))

    now = _safe_now()
    cutoff = now - timedelta(minutes=15)

    bots = (await db.execute(select(Bot).where(Bot.workspace_id == workspace_id))).scalars().all()
    for b in bots:
        if b.last_heartbeat is None or b.last_heartbeat < cutoff:
            db.add(
                Insight(
                    workspace_id=workspace_id,
                    kind="bot_heartbeat_missing",
                    severity=IncidentSeverity.warning.value,
                    title=f"Bot heartbeat missing: {b.name}",
                    summary="No heartbeat in last 15 minutes.",
                    recommended_action="Open Bot detail → Logs & Runs; verify exchange health; consider pause.",
                    metadata={"bot_id": str(b.id)},
                )
            )

    exs = (await db.execute(select(ExchangeAccount).where(ExchangeAccount.workspace_id == workspace_id))).scalars().all()
    for ex in exs:
        if (ex.rate_limit_usage or 0) >= 0.9:
            db.add(
                Insight(
                    workspace_id=workspace_id,
                    kind="rate_limit_near_cap",
                    severity=IncidentSeverity.warning.value,
                    title=f"Rate limit near cap: {ex.exchange_id}/{ex.account_label}",
                    summary=f"Rate limit usage {(ex.rate_limit_usage or 0)*100:.0f}%.",
                    recommended_action="Open Exchange Health → Rate limits; consider degraded mode rules.",
                    metadata={"exchange_account_id": str(ex.id)},
                )
            )

    await db.commit()
    return len(bots) + len(exs)
