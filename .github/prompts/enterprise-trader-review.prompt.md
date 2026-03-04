# Enterprise Trader Review Prompt

Perform a production review for CryptoEngine V1 changes.

## Review Priorities (in order)

1. Correctness and behavioral regressions.
2. Risk/compliance bypass potential.
3. Security/config/secrets handling.
4. Architecture boundary violations.
5. Missing or weak tests.
6. Observability/auditability gaps.

## Output Format

- `Findings` (severity-ordered):
  - `Severity`
  - `File:Line`
  - `Issue`
  - `Impact`
  - `Fix`
- `Open Questions`
- `Summary`

If no findings: state explicitly and include residual risks/testing gaps.
