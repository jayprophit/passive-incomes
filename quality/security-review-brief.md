# External security review scope (not an audit yet)

## In scope (proposed)
- Local-first apps OP-043, OP-045, OP-803, OP-804, OP-816, OP-819, OP-828 (auth, request parsing, restore, headers).
- Protocol adapters compiled by `scripts/compile_build.py` if writes/payments are ever enabled.
- Future hosted deployment, TLS/reverse proxy, payments, personal-data flows.

## Evidence baseline already present
- `quality/hardening-review.md`, `quality/security-self-check.json`, per-app tests, `docs/protocol-security-review.md`.

## Required before any production/write use
- Threat model workshop; external penetration test; dependency/supply-chain scan; backup/restore drill; logging/monitoring review; rate-limit bypass and auth tests; browser/E2E security tests; protocol wallet/relay security audit; incident tabletop.
