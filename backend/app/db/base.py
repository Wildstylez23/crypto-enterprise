from __future__ import annotations

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Import models so Alembic can discover them
from app.models.alerts import AlertRule, Incident, Insight, Task  # noqa: E402,F401
from app.models.audit import AuditEvent  # noqa: E402,F401
from app.models.backtests import BacktestRun  # noqa: E402,F401
from app.models.bots import Bot, Strategy  # noqa: E402,F401
from app.models.trading import Balance, ExchangeAccount, Order, PortfolioSnapshot, Position, Trade  # noqa: E402,F401
from app.models.users import User, Workspace, WorkspaceMembership  # noqa: E402,F401
