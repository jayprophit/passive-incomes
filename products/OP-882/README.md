# OP-882 — Rewards, allocation and compliance console (full-stack)

**Build stage: prototype · original artifact**

Full-stack recordkeeping and simulation console for lifetime costs, reward rules, treasury events and risk registers.

[Original artifact](OP-882_Rewards_Allocation_Compliance_Console_App.zip)

## First use

Extract the ZIP, run app/start.sh or app/start.bat, or python3 app/server.py, open http://127.0.0.1:8082 and add synthetic assumptions, cost stages, reward rules, ledger events and risk items.

DB-layer tests pass (2); production-hardening tests pass (3). Records and arithmetic only; no tokens, wallets, payouts, conversion or advice. HTTP/browser routes, native recalculation, legal/economic validation and customer testing remain outstanding.

## Evidence and boundaries

Full-stack cross-platform PWA prototype: responsive static frontend, Python stdlib JSON API, SQLite tables for assumptions/cost stages/reward rules/ledger events/risk items, summary arithmetic/export, launchers, optional Docker blueprint, production-hardening baseline. DB-layer tests pass (3), API tests pass (4); production-hardening tests pass (3). HTTP/browser routes, native recalculation, accessibility, customer, legal/economic/security and delivery gates outstanding. Records/simulation only; no token/wallet/payout/advice/compliance certification. Append-only audit_events log records CREATE/UPDATE/DELETE metadata and is read-only via API/UI; DB connections now close deterministically. Validated all-or-nothing JSON/CSV import preview/commit endpoints added (max 500 rows; IMPORT audit event). GET /api/evidence.zip evidence pack (manifest hashes, summary, data, audit CSV, README) added and logs EXPORT audit event. UI adds pure client-side SVG summary charts and an Evidence ZIP link. Restore roundtrip tests verify export/restore for actual app tables and malformed-row rejection. UI adds an import preview/commit panel and browser checks extend to charts, Evidence ZIP link and import flow.

Original SHA-256: `5b1bce368a3767f5a47c7baaae5f8a4e4ea8c9daeca3036165408388381a7691`

[Artifact manifest](../evidence/batch-016-manifest.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
