# OP-881 — Impact funding and governance platform (full-stack)

**Build stage: prototype · original artifact**

Full-stack recordkeeping prototype for impact funding pots, pledges, contributions, allocations and governance simulation.

[Original artifact](OP-881_Impact_Funding_Governance_Platform_App.zip)

## First use

Extract the ZIP, run app/start.sh (macOS/Linux) or app/start.bat (Windows), or python3 app/server.py, open http://127.0.0.1:8081 and create a synthetic pot, mock pledge, contribution, allocation and proposal.

DB-layer tests pass (2); production-hardening tests pass (3). Records only; no custody, payments, vouchers, charity transfers, tokens or binding governance. HTTP/browser routes, accessibility, legal/privacy and customer validation remain outstanding.

## Evidence and boundaries

Full-stack cross-platform PWA prototype: responsive static frontend, Python stdlib JSON API, SQLite tables for pots/pledges/contributions/allocations/proposals, summary/export, launchers, optional Docker blueprint, production-hardening baseline. DB-layer tests pass (2); production-hardening tests pass (3). HTTP/browser routes, accessibility, auth/TLS deployment, customer, charity/voucher/privacy/legal and delivery gates outstanding. Records only; no custody/payment/token. Append-only audit_events log records CREATE/UPDATE/DELETE metadata and is read-only via API/UI; DB connections now close deterministically.

Original SHA-256: `5cdbe17766c36734886dfda699650460456d4c9e90a2de5a3ab3f113d6b9a527`

[Artifact manifest](../evidence/batch-016-manifest.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
