# Blueprint — full-stack cross-platform PWA product

**Reference implementations:** [OP-045](../../products/OP-045/README.md) and [OP-043](../../products/OP-043/README.md). Full technical detail: [`docs/fullstack-architecture.md`](../../docs/fullstack-architecture.md).

## Stack choice
- Responsive HTML/CSS/JS SPA (vanilla, no build step) with PWA manifest + service worker.
- Python 3 standard-library HTTP server exposing a JSON API.
- SQLite single-file database; JSON export for portability.
- Launchers for Windows and macOS/Linux; optional Dockerfile blueprint.

## Why this stack for broad compatibility
- No Node, npm, native compiler or third-party pip package required.
- Works in modern browsers on Windows, macOS, Linux, ChromeOS, iOS/iPadOS and Android.
- Runs locally (private by default) or on any Python-capable host; Docker/cloud are options, not requirements.

## Folder structure
```text
products/OP-xxx/app/
  db.py                 # schema, validation, CRUD helpers, summaries, export
  server.py             # HTTP server, JSON API, static files, health/summary/export
  static/
    index.html          # responsive shell
    styles.css          # mobile-first + dark mode
    app.js              # tabs, forms, tables, fetch API, service worker registration
    manifest.webmanifest
    sw.js               # static shell cache
  tests/test_db.py      # database-layer tests
  start.sh  start.bat   # cross-platform launchers
  Dockerfile            # optional deployment choice (not built/tested here)
```

## Definition of done for the blueprint
- [ ] CRUD + validation + summary + export work and are tested at data layer.
- [ ] HTTP API and responsive UI tested in desktop and mobile browsers (Windows/macOS/Linux/iOS/Android).
- [ ] Auth/TLS or explicit local-only warning; backups and restore tested.
- [ ] Accessibility check; error states; no secrets; privacy wording.
- [ ] Product README, registry entry, coverage table refreshed.
