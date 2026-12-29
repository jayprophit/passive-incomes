# Full-stack PWA blueprint (Python stdlib + SQLite)

## Architecture
- Frontend: static HTML/CSS/JS PWA; responsive; accessible; external assets avoided.
- API: Python 3 standard-library HTTP server; JSON; same-origin; CSP and security headers.
- Data: SQLite single file; explicit schema; validation; export/restore.
- Deployment: local launchers; optional Docker blueprint; optional TLS; auth required for non-loopback production.
- No Node runtime, no pip dependencies, no external CDN required.

## Required files
`server.py`, `db.py`, `production.py`, `restore.py`, `static/index.html`, `static/styles.css`, `static/app.js`, `static/manifest.webmanifest`, `static/sw.js`, `tests/test_db.py`, `tests/test_production.py`, `start.sh`, `start.bat`, `Dockerfile`, `README.md`, `API.md`.

## Security baseline
Authentication (Basic/Bearer), rate limit, CSP/headers, body size limit, path traversal protection, fail-closed startup, backup/restore, no secrets in git, no default public binding.

## Product boundary
Prototype only until threat model, penetration test, accessibility, privacy, legal, operational and customer validation pass.
