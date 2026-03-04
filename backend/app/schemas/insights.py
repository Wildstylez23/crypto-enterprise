from __future__ import annotations

import uuid
from datetime import datetime
from pydantic import BaseModel


class InsightRow(BaseModel):
    id: uuid.UUID
    kind: str
    severity: str
    title: str
    summary: str | None
    recommended_action: str | None
    created_at: datetime


class TaskRow(BaseModel):
    id: uuid.UUID
    status: str
    title: str
    description: str | None
    created_at: datetime
