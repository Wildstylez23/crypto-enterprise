from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class APIModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class IdRef(APIModel):
    id: uuid.UUID


class TimeseriesPoint(APIModel):
    ts: datetime
    value: float


class Paginated(APIModel):
    items: list[Any]
    total: int
