# ADR 0001 — Freqtrade is the Backtest Engine

## Status

Accepted

## Decision

CryptoEngine V1 uses **Freqtrade** as the authoritative backtesting subsystem.

## Rationale

- avoids duplicate backtest engine logic
- preserves a clear boundary between strategy research and orchestration
- lets the platform focus on job management, persistence, normalization, and UI workflows

## Consequences

- backend code integrates through a shell adapter
- long-running backtests should be treated as jobs
- backtest outputs should be normalized into platform-friendly summaries
