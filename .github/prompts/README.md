# CryptoEngine Prompt Pack

This is the canonical modular prompt system for CryptoEngine V1 Enterprise Trader.

Use these prompts to keep work aligned with:
- `AGENTS.md`
- `backend/AGENTS.md`
- `frontend/AGENTS.md`
- `.github/copilot-instructions.md`
- `.github/instructions/*.instructions.md`

## Prompt Selection Matrix

| Intent | Prompt file |
|---|---|
| Backend implementation | `enterprise-trader-implement-backend.prompt.md` |
| Frontend implementation | `enterprise-trader-implement-frontend.prompt.md` |
| Code review / risk review | `enterprise-trader-review.prompt.md` |
| Debug / incident triage | `enterprise-trader-debug.prompt.md` |
| Decision-complete planning | `enterprise-trader-plan.prompt.md` |
| Ops runbook execution | `enterprise-trader-runbook.prompt.md` |
| Backward-compatible dispatcher | `enterprise-trader.prompt.md` |

## Standard Input Envelope

Provide request context in this shape:

```json
{
  "task": "short action label",
  "goal": "business/engineering objective",
  "scope_in": ["files, modules, or features included"],
  "scope_out": ["what is explicitly not included"],
  "constraints": ["architecture, safety, and delivery constraints"],
  "acceptance_criteria": ["testable completion criteria"],
  "files_context": ["key files, docs, or paths"],
  "env_notes": ["runtime, infra, deployment, or local caveats"]
}
```

## Output Contract (All Prompt Types)

Every execution should explicitly report:
- `Plan`
- `Changes`
- `Validation`
- `Risks`
- `Follow-ups`

## Prompt Files

- [enterprise-trader.prompt.md](./enterprise-trader.prompt.md)
- [enterprise-trader-implement-backend.prompt.md](./enterprise-trader-implement-backend.prompt.md)
- [enterprise-trader-implement-frontend.prompt.md](./enterprise-trader-implement-frontend.prompt.md)
- [enterprise-trader-review.prompt.md](./enterprise-trader-review.prompt.md)
- [enterprise-trader-debug.prompt.md](./enterprise-trader-debug.prompt.md)
- [enterprise-trader-plan.prompt.md](./enterprise-trader-plan.prompt.md)
- [enterprise-trader-runbook.prompt.md](./enterprise-trader-runbook.prompt.md)
