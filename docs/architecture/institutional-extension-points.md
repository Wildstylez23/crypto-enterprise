# Institutional Extension Points

This scaffold includes shell modules for:

- prime broker integration
- FIX protocol gateway
- real-time compliance monitoring
- AML/KYC provider integration
- on-chain proof-of-reserves snapshots
- AI-driven risk anomaly detection
- cross-chain MEV extraction research

## Design rule

These modules must remain:

- disabled by default
- environment-gated
- isolated behind adapters
- mockable in tests
- separate from the V1 core trading path unless explicitly enabled

## Current status

The included implementations are shell adapters intended for extension, not production-ready institutional workflows.
