from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class ActorRequest(BaseModel):
    actor_role: str = Field(default="operator")


class DemoWalletCreateRequest(BaseModel):
    name: str = Field(min_length=1)
    currency: str = Field(default="USD", min_length=3, max_length=8)
    start_capital: float = Field(default=10000.0, ge=0)


class ExchangeWalletConnectRequest(BaseModel):
    exchange: str = Field(min_length=2)
    account_label: str = Field(min_length=1)
    mode: Literal["live", "demo"] = "demo"
    api_key: str = ""
    api_secret: str = ""
    passphrase: str | None = None
    required_for_green: bool = False


class WalletUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1)
    currency: str | None = Field(default=None, min_length=3, max_length=8)


class RiskLimitsUpdateRequest(BaseModel):
    max_trade_notional: float | None = Field(default=None, gt=0)
    max_open_trades: int | None = Field(default=None, gt=0)
    daily_loss_cap: float | None = Field(default=None, gt=0)
    kill_switch_enabled: bool | None = None


class AlertCreateRequest(BaseModel):
    name: str = Field(default="Nieuwe alert", min_length=1)
    status: str = Field(default="active")
    severity: str = Field(default="medium")
    condition: str = Field(default="")


class AlertUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1)
    status: str | None = None
    severity: str | None = None
    condition: str | None = None


class ReportExportRequest(BaseModel):
    report_type: str = Field(default="portfolio")
    format: str = Field(default="csv")


class ChartCandlesRequest(BaseModel):
    symbol: str = Field(default="BTC/USDT")
    limit: int = Field(default=200, ge=1, le=500)
