# OP-828 — Cryptocurrency and fiat portfolio ledger (full-stack)

**Build stage: prototype · original artifact**

Crypto and fiat recordkeeping portfolio ledger PWA prototype.

[Original artifact](OP-828_Crypto_Fiat_Portfolio_Ledger_App.zip)

## First use

Extract the ZIP, run app/start.sh or app/start.bat (or python3 app/server.py), open http://127.0.0.1:8086 and record an asset and transaction with manual prices. Recordkeeping only — not financial/tax advice.

Database-layer tests pass (2). No live prices, exchange/custody integration, tax filing or auth/TLS; financial/tax/legal and customer gates outstanding.

## Evidence and boundaries

Full-stack cross-platform PWA recordkeeping prototype: assets/transactions, manual price/cost basis, summary/export, launchers, optional Docker blueprint; 2 DB-layer tests pass. Not financial/tax advice; no live data/custody/auth/TLS; customer and compliance gates outstanding. v3.0.0 local production hardening added (optional Basic/Bearer auth, in-memory rate limit, security headers/CSP, TLS option, fail-closed startup validation, JSON restore CLI, production tests); external pen test/compliance/customer gates outstanding.

Original SHA-256: `b587e4da71b1b0123fc88444c79a55a79bde50e1cc3ca25e7190d1ae34cd3f84`

[Artifact manifest](../evidence/batch-010-manifest.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
