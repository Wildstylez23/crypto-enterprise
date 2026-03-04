from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class CapabilityResponse(BaseModel):
    core: list[str]
    extensions: dict[str, str]
    flags: dict[str, bool]


class NavSnapshotResponse(BaseModel):
    nav: float
    aum: float
    realized_pnl: float
    unrealized_pnl: float
    open_positions: int
    notes: list[str]


class HealthEnvelope(BaseModel):
    status: str
    components: dict[str, Any]
