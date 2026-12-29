# OP-045 — Contractor management application

**Build stage: prototype · original artifact**

Local-first full-stack contractor management PWA prototype.

[Original artifact](OP-045_Contractor_Management_App.zip)

## First use

Extract the ZIP, then run `start.sh` (macOS/Linux) or `start.bat` (Windows) in `app/`, or run `python3 server.py`; open http://127.0.0.1:8080 and add workers, training, assets, mileage or a site diary entry.

Database-layer tests pass (2). The prototype is local-first with no auth/TLS; browser/HTTP routes, native packaging and commercial gates remain outstanding.

## Evidence and boundaries

Full-stack cross-platform PWA prototype: responsive HTML/CSS/JS frontend, Python stdlib JSON API, SQLite database, JSON export, Windows/macOS/Linux launchers, optional Docker blueprint; 2 DB-layer tests pass. HTTP/browser, auth/TLS and commercial gates outstanding.

Original SHA-256: `2fa2d444ac88def82e2ee83afa857fca9cb1ed5a09f305ee443fb677687f8e15`

[Artifact manifest](../evidence/batch-007-manifest.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
