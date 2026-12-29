# OP-043 — Online invoice management

**Build stage: prototype · original artifact**

Local-first full-stack invoice management PWA prototype.

[Original artifact](OP-043_Online_Invoice_Management_App.zip)

## First use

Extract the ZIP, then run `start.sh` (macOS/Linux) or `start.bat` (Windows) in `app/`, or run `python3 server.py`; open http://127.0.0.1:8081 and add a client, invoice and payment.

Database-layer tests pass (2). The prototype is local-first with no auth/TLS; browser/HTTP routes, e-invoicing compliance and checkout remain unqualified.

## Evidence and boundaries

Full-stack cross-platform PWA prototype: responsive HTML/CSS/JS frontend, Python stdlib JSON API, SQLite database, clients/invoices/payments, derived statuses/summary/export, Windows/macOS/Linux launchers, optional Docker blueprint; 2 DB-layer tests pass. HTTP/browser, auth/TLS, e-invoicing compliance and commercial gates outstanding.

Original SHA-256: `6eba2b23368af651a7259f49059a2f5f388e511e199f16a7b63ce9486bce22ad`

[Artifact manifest](../evidence/batch-007-manifest.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
