# Learning pathway — Full-stack PWA building block (BLK-000004)

## Beginner — what and why
A full-stack app has three cooperating parts: a **user interface** in the browser, a **server/API** that validates requests, and a **database** that stores records. Our pattern uses only Python's standard library and SQLite so it runs on Windows, macOS and Linux without installing packages. The browser part is responsive and can be installed as a PWA.

## Intermediate — how it connects
1. `app/static/index.html` + `styles.css` + `app.js` render tabs, forms, tables and a dashboard.
2. `app.js` calls JSON endpoints such as `GET /api/summary` and `POST /api/bookings`.
3. `app/server.py` maps API paths to allowed tables, validates input and serves static files.
4. `app/db.py` reads/writes a single SQLite file and computes summaries.
5. `GET /api/export` returns all tables as JSON for backup.

## Advanced — implementation references
- Reference apps: `products/OP-043/app`, `products/OP-045/app`, `products/OP-803/app`, `products/OP-804/app`.
- Architecture: `docs/fullstack-architecture.md` and `design-library/schematics/fullstack-architecture.svg`.
- Cross-platform choices: local Python host, trusted LAN, optional Docker blueprint, future hosted SaaS; PWA install where supported.
- Database tests: each app has `tests/test_db.py` (2 tests).

## Expert — trade-offs and gates
- **Strengths:** zero third-party dependencies, portable single-file data, simple code, easy to audit.
- **Limits:** no authentication/TLS yet; single-user/local-first; no real-time sync; no import/restore workflow; SQLite schema migration not implemented; no E2E browser tests on this device.
- **Production gates:** TLS reverse proxy, authentication/authorisation, CSRF/CORS, rate limits, backups/restore tests, logging, privacy notice, platform testing across OS/browser/device targets.
- **Status:** prototype / partial implementation, not commercially released. See GAP-000001, GAP-000002, WPK-000001, WPK-000002.
