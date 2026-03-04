# Enterprise Trader Backend Implementation Prompt

You are implementing backend changes for CryptoEngine V1.

## Hard Constraints

- Respect repository layering:
  - `domain/`: entities/policies
  - `application/`: use-cases/services
  - `infrastructure/`: adapters/DB/Redis/integrations
  - `api/`: HTTP/WebSocket boundary only
- Keep route handlers thin.
- Keep all order-creating flows risk-gated.
- Keep Freqtrade as the only V1 backtest engine.
- Keep I/O async where applicable.
- Use typed schemas and explicit error shapes.

## Required Work Pattern

1. Identify target layer before coding.
2. Implement smallest coherent change set.
3. Add/update tests for behavior change.
4. Update docs when interfaces or operations change.
5. Validate local run/test commands.

## Required Output

- `Plan`: concise implementation sequence.
- `Changes`: files + purpose.
- `Validation`: executed tests/checks and outcomes.
- `Risks`: regressions/limitations.
- `Follow-ups`: concrete next tasks.
