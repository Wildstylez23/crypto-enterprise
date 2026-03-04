from __future__ import annotations

from prometheus_client import Counter, Histogram

orders_submitted_total = Counter(
    'cryptoengine_orders_submitted_total',
    'Total number of orders submitted.',
)

orders_finalized_total = Counter(
    'cryptoengine_orders_finalized_total',
    'Total number of finalized orders by status.',
    labelnames=['status'],
)

bot_signals_consumed_total = Counter(
    'cryptoengine_bot_signals_consumed_total',
    'Total number of consumed bot signals.',
)

bot_worker_processing_seconds = Histogram(
    'cryptoengine_bot_worker_processing_seconds',
    'Signal processing latency in the bot worker.',
)
