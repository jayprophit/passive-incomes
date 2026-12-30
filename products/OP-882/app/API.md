# OP-882 API

Local prototype API; same-origin; JSON; no external integration.

- `GET /api/health` — app check
- `GET /api/meta` — title, description, table field metadata, boundaries
- `GET /api/summary` — computed summary
- `GET /api/export` — JSON export of all tables
- `GET /api/evidence.zip` — ZIP evidence pack: manifest with SHA-256 hashes, summary JSON, data JSON, audit CSV and README; logs EXPORT audit event
- `GET /api/audit` — read-only append-only audit events
- `POST /api/import/preview` — validate JSON rows or CSV text without writing
- `POST /api/import/commit` — all-or-nothing validated import (max 500 rows; logs IMPORT audit event; rejects read-only tables)
- `GET /api/<table>` — list records
- `GET /api/<table>/<id>` — fetch record
- `POST /api/<table>` — create record (validates required/numeric fields)
- `PUT /api/<table>/<id>` — update record
- `DELETE /api/<table>/<id>` — delete record
- `GET /` and `/static/*` — PWA assets

Tables: assumptions, cost_stages, reward_rules, ledger_events, risk_items. Errors return `{"error": "..."}` with 400/404/429/500. Authentication, if enabled, uses HTTP Basic or Bearer token. No CORS wildcard. Request body limit 2 MB.
