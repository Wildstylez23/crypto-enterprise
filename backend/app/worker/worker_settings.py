from __future__ import annotations

from arq.connections import RedisSettings

from app.core.config import settings
from app.worker.tasks import compute_insights_job, run_backtest_job


class WorkerSettings:
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    functions = [run_backtest_job, compute_insights_job]
    job_timeout = 60 * 60
