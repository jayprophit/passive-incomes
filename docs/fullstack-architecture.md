# Full-stack reference architecture (cross-platform prototype pattern)

This document defines the full-stack pattern used by OP-045 Contractor Manager and OP-043 Invoice Manager. It is also the blueprint for future W3 standalone-software builds: every new full-stack product should provide a frontend, backend/API, persistent data store, tests, run instructions for Windows/macOS/Linux and documented deployment choices.

![Full-stack architecture schematic](../design-library/schematics/fullstack-architecture.svg)

## Layers

| Layer | Implementation | Cross-platform property |
|---|---|---|
| **Presentation / frontend** | Static responsive HTML5 + CSS + vanilla JavaScript SPA, installable PWA (`manifest.webmanifest`, service worker), light/dark themes | Runs in modern browsers on Windows, macOS, Linux, ChromeOS, iOS/iPadOS and Android — no build step, no Node |
| **API / backend** | Python 3 standard-library HTTP server (`http.server.ThreadingHTTPServer`), JSON REST endpoints, validation/error handling | Runs anywhere Python 3.9+ is installed; no third-party packages |
| **Data / persistence** | SQLite single-file database via `sqlite3`; schema auto-created; JSON export endpoint | SQLite files are portable across OSes; backup is a file copy |
| **Packaging / launch** | `.sh` and `.bat` launchers, direct `python3 server.py`, optional Dockerfile blueprint | Works on Windows, macOS, Linux/WSL; Docker as an optional choice |
| **Tests** | Python `unittest` database-layer tests using temporary SQLite files | No subprocess or mobile-specific dependency |

## API conventions (reference implementations)

| Method & path | Purpose |
|---|---|
| `GET /api/health` | Liveness check and app/version metadata |
| `GET /api/summary` | Dashboard metrics (counts, totals, reminders) |
| `GET /api/<table>` | List records for an allowed table |
| `POST /api/<table>` | Create a record (JSON body, server-side validation) |
| `GET /api/<table>/<id>` | Fetch one record |
| `PUT /api/<table>/<id>` | Update a record |
| `DELETE /api/<table>/<id>` | Delete a record |
| `GET /api/export` | Download a JSON backup of all tables |
| `GET /api/invoices/enriched` | (OP-043) invoices joined with client name, paid/outstanding totals and derived status |
| `GET /` and static paths | Serve the responsive PWA frontend; `/sw.js` and `/manifest.webmanifest` served at root scope |

API responses are JSON. Errors return `{"error": "..."}` with an HTTP 4xx/5xx status. Table names are allow-listed; values are validated and parameterised in SQL statements.

## Data models

### OP-045 Contractor Manager
- `workers(id, name, role, team, phone, active)`
- `training(id, worker_id, course, completed, expires, notes)`
- `assets(id, name, category, serial, purchase_date, purchase_cost, status, location, next_service, notes)`
- `mileage(id, date, driver, journey, purpose, miles, rate, cost, notes)` — cost = miles × rate
- `site_diary(id, date, site, supervisor, weather, workers, summary, issues, signed_off)`

### OP-043 Invoice Manager
- `clients(id, name, email, phone, address, tax_ref, notes)`
- `invoices(id, invoice_no, client_id, issue_date, due_date, description, amount, notes)`
- `payments(id, invoice_id, date, amount, method, notes)`
- Derived invoice status: `Paid` when outstanding ≤ 0.005; `Overdue` when due date is past and outstanding > 0; `Part-paid` when some payment exists; otherwise `Outstanding`.

## Deployment choices (multiple options)

| Choice | How | Best for | Status / caveats |
|---|---|---|---|
| **A. Local single-user** | Run `python3 server.py` on the device/laptop; open `http://127.0.0.1:8080` (or 8081) | Personal use, privacy, offline, testing | Works on any desktop OS; default binding is localhost only |
| **B. Trusted LAN self-host** | Run with `--host 0.0.0.0` on one machine; other devices on the same network open `http://<host-ip>:<port>` | Office/team shared use | No auth/TLS yet; trusted network only; firewall and backups needed |
| **C. Optional Docker container** | Build the included Dockerfile; mount a data volume for `/data` | Servers/NAS/cloud VM | Dockerfile is an untested blueprint in this repo; add TLS/auth before exposure |
| **D. Future hosted SaaS** | Wrap API behind reverse proxy + auth + managed DB/backups | Paid subscription product | Requires auth, tenancy, privacy, billing, monitoring, support; not built |
| **E. PWA install** | Browser "Install app"/"Add to Home Screen" | Phone/tablet/desktop launcher feel | Works over localhost/HTTPS; static shell cached; data still needs host |
| **F. Static export** | Use `/api/export` JSON backup | Archiving and portability | No import workflow yet (future improvement) |

## Security and production checklist

The prototypes are **local-first and not hardened**. Before public deployment:

- [ ] Put behind HTTPS (TLS) with a reverse proxy or managed platform.
- [ ] Add authentication, session management and authorisation/role boundaries.
- [ ] Add CSRF/Origin checks if cookie-based auth is used; restrict CORS; set security headers.
- [ ] Add rate limiting, request size limits, audit logging and error monitoring.
- [ ] Add backup/restore and migration strategy; test restore.
- [ ] Validate business rules server-side (client IDs exist, payments do not exceed invoice without explicit credit note, training date formats, etc.).
- [ ] Add automated HTTP/API and browser/E2E tests on Windows/macOS/Linux + mobile viewport.
- [ ] Complete privacy notice, terms, retention and (if selling) tax/refund/licence terms.
- [ ] Run dependency and container scanning if dependencies/Docker are introduced.
- [ ] Do not expose the default server to the internet.

## Reusing the blueprint for new products

1. Copy the `app/` structure (`db.py`, `server.py`, `static/`, `tests/`, launchers, Dockerfile blueprint).
2. Define allow-listed tables, validation rules, required fields and derived summaries.
3. Build one responsive UI with tabs, forms, tables and a dashboard/export button.
4. Write database-layer tests using temporary SQLite files.
5. Test browser/HTTP routes on at least one desktop and one mobile browser.
6. Add the product README with run instructions for Windows/macOS/Linux, compatibility notes, security limits and the catalogue ID.
7. Register status `prototype` (then `beta`/`built`/`released` only as gates are met) and rerun `scripts/build_catalog.py` and `scripts/build_coverage.py`.
