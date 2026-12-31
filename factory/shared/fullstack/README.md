# Shared full-stack components

Canonical reusable reference implementation extracted from OP-881/OP-882 prototype patterns (local-first PWA + Python stdlib JSON API + SQLite + JSON export/restore + production-hardening baseline).

## Reference files
- `production.py` — optional Basic/Bearer auth, in-memory rate limit, CSP/security headers, fail-closed startup validation.
- `restore.py` — validated JSON restore (rejects unknown tables/columns; transactional replacement).
- App-level reference modules live in `products/OP-881/app/` and `products/OP-882/app/`:
  - `db.py` — app-scoped SQLite schema, validation, deterministic closing connections, audit events, validated import helpers
  - `server.py` — JSON API, static PWA serving, import preview/commit, evidence ZIP export, security guard
  - `static/` — responsive UI, summary charts, import panel, evidence link
  - `tests/` — DB/export-restore roundtrip, API/import/evidence tests, production hardening tests
  - `Dockerfile`, `start.sh`, `start.bat` — local launch and optional container blueprint

## Extraction status
- **Extracted as canonical references:** `production.py`, `restore.py`.
- **Not yet packaged as an installable library:** `db.py`, `server.py`, `static/` and tests remain app-specific references. Do not claim a reusable package exists until abstraction and shared tests are created.
- Each product package remains standalone with no Node/pip runtime dependencies.

## Anti-overreach rules
- Do not impose a server/database on standalone docs, CAD, audio, video or templates.
- No real payments, tokens, custody, exchange keys or customer data.
- Security baseline is not certification; independent review/pen-test required before production.
