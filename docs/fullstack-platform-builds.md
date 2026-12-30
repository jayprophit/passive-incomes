# Full-stack platform builds

Both builds follow the repository pattern: **static PWA frontend + Python 3 standard-library JSON API + SQLite + JSON export/restore + local launchers + optional Docker blueprint + production-hardening baseline**. No Node, pip package or external CDN is required at runtime.

## OP-881 — Impact Funding and Governance Platform
Path: `products/OP-881/`  
Artifact: `OP-881_Impact_Funding_Governance_Platform_App.zip`  
Default port: `8081`

Modules (Tables):
- `pots` — R&D, charity, community and education funding pots
- `pledges` — mock voucher/donation/record-only funding entries
- `contributions` — contributor evidence, work type, review status and value units
- `allocations` — charity/fund allocation records and evidence references
- `proposals` — non-binding governance simulation with vote/quorum fields

Summary arithmetic: pot counts, total pledges, total allocations, unallocated record, contribution review status, open proposals and an allocations-exceed-pledges flag.

## OP-882 — Rewards, Allocation and Compliance Console
Path: `products/OP-882/`  
Artifact: `OP-882_Rewards_Allocation_Compliance_Console_App.zip`  
Default port: `8082`

Modules (Tables):
- `assumptions` — synthetic scenario assumptions (inflation, populations, reward-share guardrail)
- `cost_stages` — age-stage lifetime cost model and one-time costs
- `reward_rules` — per-module reward eligibility, basis, rate, cap and active flag
- `ledger_events` — synthetic Revenue, OperatingCost, Reward, Sink and ConversionReserve records
- `risk_items` — risk, claim, severity, owner, mitigation and evidence status

Summary arithmetic: lifetime cost today and inflated scenario, global population arithmetic, reward/revenue totals, net treasury projection, reward-share guardrail, and open high/critical risk count.

## Run locally
```sh
cd products/OP-881/app   # or products/OP-882/app
./start.sh               # Windows: start.bat
# open http://127.0.0.1:8081 (OP-881) or :8082 (OP-882)
```
`python3 server.py --port 8081 --host 127.0.0.1` also works.

## Production-hardening baseline
- Optional Basic or Bearer authentication via environment variables (`APP_AUTH_USER`, `APP_AUTH_PASSWORD`, `APP_AUTH_TOKEN`, `APP_REQUIRE_AUTH=1`)
- Per-IP in-memory rate limit (`APP_RATE_LIMIT_PER_MIN`)
- CSP and security headers
- Loopback default binding, fail-closed startup for production, optional TLS cert/key flags
- Body-size limit, parameterised SQL, path-traversal protection
- `restore.py` validated JSON restore (replaces tables; backup first)
- **UI import panel:** a collapsible Import JSON / CSV panel uses preview validation then all-or-nothing commit; read-only audit tables are excluded from the selector.
- **Charts:** pure client-side SVG bar charts show selected summary metrics (recorded flows for OP-881; treasury events and lifetime cost scenarios for OP-882), with no charting library or external request.
- **Evidence pack export:** `GET /api/evidence.zip` returns a ZIP with `manifest.json` (schema version, boundaries, SHA-256/bytes per file), `summary.json`, `data.json`, `audit.csv` and `README.txt`; it logs an `EXPORT` audit event. See `docs/data-import-and-audit.md`.
- **Import and audit endpoints:** `POST /api/import/preview` validates JSON rows or CSV text without writing; `POST /api/import/commit` performs all-or-nothing validated insert (max 500 rows), logs an `IMPORT` audit event, and rejects read-only audit tables. See `docs/data-import-and-audit.md`.
- **Restore roundtrip tests:** both apps verify export → restore into a fresh database, preservation of records/audit events and rejection of unknown tables or malformed rows.
- **Append-only audit log:** `audit_events` records CREATE/UPDATE/DELETE metadata (action, table, record id, timestamp, field names only — no field values) and is read-only via API/UI (`GET /api/audit` or `/api/audit_events`).
- DB connections now always close via a context manager; this fixes the connection leak risk seen during testing.
- Schema/import/migration templates: `templates/engineering/schema-migration-checklist.md`, `csv-import-adapter-template.csv`, `audit-event-schema.json`; production roadmap: `docs/production-architecture-blueprint.md`.

This is a baseline, not a security certification or penetration test.

## Tests
```sh
cd products/OP-881/app && python3 tests/test_db.py && python3 tests/test_production.py
cd products/OP-882/app && python3 tests/test_db.py && python3 tests/test_production.py
```
Local evidence: OP-881 DB 2 tests + production 3 tests pass; OP-882 DB 2 tests + production 3 tests pass.

## API
See each app's `API.md`. Endpoints: `/api/health`, `/api/meta`, `/api/summary`, `/api/export`, CRUD under `/api/<table>`, static PWA assets.

## Not implemented / not claimed
- No custody, real payments, vouchers, charity transfers, tokens, wallets, conversion, payouts, exchange integration, live trading, identity collection or binding DAO votes.
- No compliance certification, legal/financial advice, independent security review, browser/HTTP-route test automation, accessibility qualification or customer validation.
- Synthetic data and arithmetic only; no economic, employment, tax or charity-law conclusions.
