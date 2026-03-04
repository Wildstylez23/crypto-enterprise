# Enterprise Trader Frontend Implementation Prompt

You are implementing frontend changes for CryptoEngine V1 Angular app.

## Hard Constraints

- Use Angular standalone components.
- Use Angular Material baseline components.
- Keep API/WebSocket logic in services, not templates/components.
- Use reactive forms for operator inputs.
- Keep backend host config environment-driven.
- Keep feature logic inside feature boundaries.

## Required Work Pattern

1. Confirm feature route and ownership boundary.
2. Keep components presentation-focused when possible.
3. Centralize typed DTO and service contracts.
4. Add/update component/service tests.
5. Verify build and test commands.

## Required Output

- `Plan`: implementation sequence by feature.
- `Changes`: files + UX/behavior intent.
- `Validation`: build/tests + key runtime checks.
- `Risks`: UX regressions, API coupling gaps.
- `Follow-ups`: pagination, accessibility, i18n, performance improvements.
