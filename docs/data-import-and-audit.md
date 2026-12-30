# Data import, provenance and audit

**Status:** implemented in OP-881 and OP-882 prototype APIs. Prototype only — no legal, financial, privacy or compliance certification.

## Endpoints
- `POST /api/import/preview`
  - JSON body: `{"table": "pots", "format": "json", "rows": [{...}]}`
  - or CSV body: `{"table": "pots", "format": "csv", "data": "header,...\nrow,...\n"}`
  - Validates required fields, numeric coercion and read-only tables without writing.
  - Returns total/valid/invalid counts, row-level errors and a small preview.
- `POST /api/import/commit`
  - Same payload; rejects if any row is invalid (all-or-nothing).
  - Maximum 500 rows per request; protected by existing auth/rate limits/size limit.
  - Inserts inside one SQLite transaction and logs one `IMPORT` audit event with row count and first record ID.
  - Returns 201 with imported IDs or 400 with the validation report.
- Read-only `audit_events` cannot be imported, updated or deleted (403).

## Evidence pack export
- `GET /api/evidence.zip` creates a ZIP containing `manifest.json` (app ID, title, schema version, generated UTC, boundaries, limitations and SHA-256/bytes for every file), `summary.json`, `data.json`, `audit.csv` and `README.txt`.
- The export logs an `EXPORT` audit event before capturing the data, so the export includes that event.
- Hash manifests are integrity checks for the exported files only — not tamper-evident storage, independent audit, legal evidence or compliance certification.

## Provenance rules
- Import only data you own or are licensed to use.
- Keep the original file, source URL, licence, date and hash outside the database or in notes.
- Validate with preview first; back up/export before commit.
- Imports are not verification of accuracy, consent, rights or legal basis.
- No external scraping or live data feeds are included.

## Audit event limitations
- Append-only at application/API level (no update/delete routes); not tamper-evident/WORM storage.
- Actor is the local placeholder `local-prototype`; no user identity until real auth/RBAC exists.
- Details store field names and row counts, not field values.
- Imports/restores are administrative operations and need real actor/reason logging in production.

## Production hardening required next
Central audit store with authenticated actor/IP/reason, tamper evidence, retention policy, monitoring/alerting and backup/restore drill.
