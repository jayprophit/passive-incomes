# OP-882 — Rewards, allocation and compliance console (full-stack)

**Build stage: prototype · original artifact**

Full-stack recordkeeping and simulation console for lifetime costs, reward rules, treasury events and risk registers.

[Original artifact](OP-882_Rewards_Allocation_Compliance_Console_App.zip)

## First use

Extract the ZIP, run app/start.sh or app/start.bat, or python3 app/server.py, open http://127.0.0.1:8082 and add synthetic assumptions, cost stages, reward rules, ledger events and risk items.

DB-layer tests pass (2); production-hardening tests pass (3). Records and arithmetic only; no tokens, wallets, payouts, conversion or advice. HTTP/browser routes, native recalculation, legal/economic validation and customer testing remain outstanding.

## Evidence and boundaries

Full-stack cross-platform PWA prototype: responsive static frontend, Python stdlib JSON API, SQLite tables for assumptions/cost stages/reward rules/ledger events/risk items, summary arithmetic/export, launchers, optional Docker blueprint, production-hardening baseline. DB-layer tests pass (2), API tests pass (3); production-hardening tests pass (3). HTTP/browser routes, native recalculation, accessibility, customer, legal/economic/security and delivery gates outstanding. Records/simulation only; no token/wallet/payout/advice/compliance certification. Append-only audit_events log records CREATE/UPDATE/DELETE metadata and is read-only via API/UI; DB connections now close deterministically. Validated all-or-nothing JSON/CSV import preview/commit endpoints added (max 500 rows; IMPORT audit event).

Original SHA-256: `24fa78fd9c08d45888bdbe31eb6b0b030ea7933c3db2bec5bed8485d093e95c2`

[Artifact manifest](../evidence/batch-016-manifest.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
