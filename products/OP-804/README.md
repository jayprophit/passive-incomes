# OP-804 — Expense claims and receipt register (full-stack)

**Build stage: prototype · original artifact**

Local-first full-stack expense claims and receipt register PWA prototype.

[Original artifact](OP-804_Expense_Claims_and_Receipt_Register_App.zip)

## First use

Extract the ZIP, run app/start.sh (macOS/Linux) or app/start.bat (Windows), or python3 app/server.py; open http://127.0.0.1:8083, add staff, then add and review expense claims.

Database-layer tests pass (2). Local-first prototype without auth/TLS; receipt attachments, accounting/tax integrations and browser/HTTP tests remain outstanding.

## Evidence and boundaries

Full-stack cross-platform PWA prototype: responsive HTML/CSS/JS frontend, Python stdlib JSON API, SQLite database, summary/export, Windows/macOS/Linux launchers, optional Docker blueprint; 2 DB-layer tests pass. HTTP/browser, auth/TLS, receipt attachments where applicable and commercial gates outstanding. v3.0.0 local production hardening added (optional Basic/Bearer auth, in-memory rate limit, security headers/CSP, TLS option, fail-closed startup validation, JSON restore CLI, production tests); external pen test/compliance/customer gates outstanding.

Original SHA-256: `f61ba1434772e799e2b7a7f8b6c7cae5a0d7f230250ad9e548c16f15cae7f860`

[Artifact manifest](../evidence/batch-008-manifest.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
