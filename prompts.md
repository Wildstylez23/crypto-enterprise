# CryptoEngine Prompt Entry Guide

This file is the operator-facing entrypoint for prompt usage in this repository.

## Canonical Prompt Pack

Use the modular prompt pack under:
- `.github/prompts/README.md`

Quick links:
- `.github/prompts/enterprise-trader.prompt.md` (dispatcher)
- `.github/prompts/enterprise-trader-implement-backend.prompt.md`
- `.github/prompts/enterprise-trader-implement-frontend.prompt.md`
- `.github/prompts/enterprise-trader-review.prompt.md`
- `.github/prompts/enterprise-trader-debug.prompt.md`
- `.github/prompts/enterprise-trader-plan.prompt.md`
- `.github/prompts/enterprise-trader-runbook.prompt.md`

## Usage

1. Read nearest `AGENTS.md`.
2. Pick the prompt by task intent from `.github/prompts/README.md`.
3. Provide context in the standard input envelope.
4. Enforce non-negotiables (risk gates, async IO, Freqtrade boundary, auditability).

## Archived Research

The previous long-form research content is preserved at:
- `docs/research/crypto-trading-landscape-2026-archive.md`
