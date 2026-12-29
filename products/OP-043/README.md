# OP-043 — Online invoice management

**Build stage: prototype · original artifact**

Local-first full-stack invoice management PWA prototype.

[Original artifact](OP-043_Online_Invoice_Management_App.zip)

## First use

Extract the ZIP, then run `start.sh` (macOS/Linux) or `start.bat` (Windows) in `app/`, or run `python3 server.py`; open http://127.0.0.1:8081 and add a client, invoice and payment.

Database-layer tests pass (2). The prototype is local-first with no auth/TLS; browser/HTTP routes, e-invoicing compliance and checkout remain unqualified.

## Evidence and boundaries

Full-stack cross-platform PWA prototype: responsive HTML/CSS/JS frontend, Python stdlib JSON API, SQLite database, clients/invoices/payments, derived statuses/summary/export, Windows/macOS/Linux launchers, optional Docker blueprint; 2 DB-layer tests pass. HTTP/browser, auth/TLS, e-invoicing compliance and commercial gates outstanding. v3.0.0 local production hardening added (optional Basic/Bearer auth, in-memory rate limit, security headers/CSP, TLS option, fail-closed startup validation, JSON restore CLI, production tests); external pen test/compliance/customer gates outstanding.

Original SHA-256: `13ef94278859fe3027fec74c021ed428c62692adf69352db7bb708eaab0552f5`

[Artifact manifest](../evidence/batch-007-manifest.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
