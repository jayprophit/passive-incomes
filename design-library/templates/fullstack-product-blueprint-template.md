# Full-stack product blueprint template

Copy `products/OP-045/app/` or `products/OP-043/app/` as the starting structure.

- **Catalogue ID(s):**
- **Product:**  **Buyer:**  **Core outcome:**
- **Frontend:** responsive HTML/CSS/JS SPA + PWA; tabs, forms, tables, dashboard, light/dark mode
- **Backend:** Python 3 standard-library HTTP JSON API (`http.server`), allow-listed tables, server-side validation
- **Data:** SQLite single-file DB; schema; backup/export JSON
- **Entities / fields:** (list required and optional fields, relations, derived totals/status)
- **API endpoints:** health, summary, list/create/read/update/delete per table, export
- **Derived logic / validation rules:**
- **Tests:** unit tests for DB/validation/summary; future API/browser tests
- **Run:** `start.sh`, `start.bat`, `python3 server.py`; no pip dependencies target
- **Deployment choices:** local localhost / trusted LAN / Docker blueprint / future hosted SaaS
- **Security gates before public hosting:** TLS, auth, roles, CSRF/CORS, rate limits, backups, logging, privacy
- **Data model portability:** JSON export; import/restore (future)
