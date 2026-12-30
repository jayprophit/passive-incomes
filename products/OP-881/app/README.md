# OP-881 — Impact Funding and Governance Platform

Dependency-free local-first full-stack prototype: responsive PWA frontend + Python 3 standard-library JSON API + SQLite database + JSON export/restore + optional auth/rate-limit/security headers/TLS baseline.

**Not** financial, investment, legal, tax, charity, compliance or security advice. No custody, payments, tokens, wallets, payouts, live data, identity collection or binding governance.

## Run locally
- macOS/Linux: `./start.sh` (or `PORT=8081 ./start.sh`)
- Windows: `start.bat`
- Any: `python3 server.py --port 8081 --host 127.0.0.1`
- Open `http://127.0.0.1:8081`

## Production-hardening baseline
Defaults bind to loopback. For non-loopback use, set `APP_REQUIRE_AUTH=1` with `APP_AUTH_USER`/`APP_AUTH_PASSWORD` or `APP_AUTH_TOKEN`; `APP_ENV=production` requires auth and TLS (`--certfile`/`--keyfile`) or a reviewed TLS proxy (`APP_TLS_TERMINATED=1`). See `production.py`.

## Modules
- Append-only `audit_events` log (read-only from API/UI; records CREATE/UPDATE/DELETE metadata)
pots, pledges, contributions, allocations, proposals

## Import panel
The UI includes a collapsible Import JSON / CSV panel that calls the preview endpoint without writing and then the all-or-nothing commit endpoint. Read-only audit tables are excluded from the selector.

## Summary charts
Pure client-side SVG bar charts show selected summary metrics (recorded flows for OP-881; treasury events and lifetime cost scenarios for OP-882). Charts are illustrative only; no charting library or external request is used.

## Evidence export
`GET /api/evidence.zip` returns a ZIP containing `manifest.json` (hashes/bytes, schema version, boundaries), `summary.json`, `data.json`, `audit.csv` and `README.txt`; it logs an `EXPORT` audit event.

## Import
`POST /api/import/preview` and `/api/import/commit` accept JSON `{"table":..., "format":"json", "rows":[...]}` or CSV `{"table":..., "format":"csv", "data":"header,...\n..."}`. Preview validates without writing; commit is all-or-nothing (up to 500 rows), logs an IMPORT audit event, and rejects read-only tables. Import only from trusted/authorised data, keep a backup first, and record provenance manually.

## Tests
`cd app && python3 tests/test_db.py && python3 tests/test_production.py`

## Backup and restore
`GET /api/export` downloads JSON. Restore with `python3 restore.py backup.json --yes` (replaces current tables; back up first).

## Limits
Prototype recordkeeping/simulation only. Browser/HTTP route coverage, accessibility, independent security/pen test, native packaging, legal/regulatory review and real customer validation remain outstanding.
