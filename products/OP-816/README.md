# OP-816 — Product validation sprint tracker (full-stack)

**Build stage: prototype · original artifact**

Local-first full-stack product validation sprint tracker PWA prototype.

[Original artifact](OP-816_Product_Validation_Sprint_Tracker_App.zip)

## First use

Extract the ZIP, run app/start.sh or app/start.bat (or python3 app/server.py), open http://127.0.0.1:8084, add an opportunity with validation status and log evidence.

Database-layer tests pass (2). Local-first prototype without auth/TLS; browser/HTTP routes, scoring formulas and commercial gates remain outstanding.

## Evidence and boundaries

Full-stack cross-platform PWA prototype: responsive frontend, Python stdlib JSON API, SQLite validation/evidence tables, summary/export, Windows/macOS/Linux launchers, optional Docker blueprint; 2 DB-layer tests pass. HTTP/browser/auth/TLS/customer gates outstanding. v3.0.0 local production hardening added (optional Basic/Bearer auth, in-memory rate limit, security headers/CSP, TLS option, fail-closed startup validation, JSON restore CLI, production tests); external pen test/compliance/customer gates outstanding.

Original SHA-256: `8bc348c11f0bee6c43adfc85a764dd26885a650f266ee5b63be1af14ce38fad3`

[Artifact manifest](../evidence/batch-009-manifest.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
