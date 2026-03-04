from __future__ import annotations

from enum import Enum


class Role(str, Enum):
    admin = "admin"
    trader = "trader"
    viewer = "viewer"


class ExchangeStatus(str, Enum):
    healthy = "healthy"
    degraded = "degraded"
    down = "down"


class BotStatus(str, Enum):
    active = "active"
    paused = "paused"
    error = "error"
    paper = "paper"
    draft = "draft"


class Side(str, Enum):
    long = "long"
    short = "short"
    buy = "buy"
    sell = "sell"


class OrderStatus(str, Enum):
    open = "open"
    closed = "closed"
    canceled = "canceled"
    rejected = "rejected"


class IncidentSeverity(str, Enum):
    info = "info"
    warning = "warning"
    critical = "critical"


class IncidentStatus(str, Enum):
    open = "open"
    acknowledged = "acknowledged"
    resolved = "resolved"
    snoozed = "snoozed"


class TaskStatus(str, Enum):
    open = "open"
    done = "done"
    snoozed = "snoozed"


class BacktestStatus(str, Enum):
    queued = "queued"
    running = "running"
    success = "success"
    failed = "failed"
