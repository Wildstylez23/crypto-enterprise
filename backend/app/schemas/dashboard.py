from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel


class KPI(BaseModel):
    key: str
    title: str
    primary: float | str
    secondary: str | None = None
    status: str | None = None
    tooltip: str | None = None


class DashboardKPIResponse(BaseModel):
    currency: str
    from_ts: datetime
    to_ts: datetime
    kpis: list[KPI]


class EquityCurveResponse(BaseModel):
    currency: str
    points: list[dict]


class PnLBreakdownItem(BaseModel):
    label: str
    value: float


class PnLBreakdownResponse(BaseModel):
    mode: str
    items: list[PnLBreakdownItem]


class ExposureItem(BaseModel):
    symbol: str
    gross: float
    net: float


class ExposureResponse(BaseModel):
    items: list[ExposureItem]


class DrawdownPoint(BaseModel):
    ts: datetime
    equity: float
    drawdown: float


class DrawdownResponse(BaseModel):
    currency: str
    points: list[DrawdownPoint]
