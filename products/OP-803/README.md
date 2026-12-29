# OP-803 — Appointment and booking manager (full-stack)

**Build stage: prototype · original artifact**

Local-first full-stack appointment and booking manager PWA prototype.

[Original artifact](OP-803_Appointment_and_Booking_Manager_App.zip)

## First use

Extract the ZIP, run app/start.sh (macOS/Linux) or app/start.bat (Windows), or python3 app/server.py; open http://127.0.0.1:8082, add a client and service, then create a booking.

Database-layer tests pass (2). Local-first prototype without auth/TLS; browser/HTTP routes, reminders, payments and native packaging remain outstanding.

## Evidence and boundaries

Full-stack cross-platform PWA prototype: responsive HTML/CSS/JS frontend, Python stdlib JSON API, SQLite database, summary/export, Windows/macOS/Linux launchers, optional Docker blueprint; 2 DB-layer tests pass. HTTP/browser, auth/TLS, receipt attachments where applicable and commercial gates outstanding. v3.0.0 local production hardening added (optional Basic/Bearer auth, in-memory rate limit, security headers/CSP, TLS option, fail-closed startup validation, JSON restore CLI, production tests); external pen test/compliance/customer gates outstanding.

Original SHA-256: `8d32d0c7018672ce23614e57ecfeb2a9b65162d430df20e29c2904c655445f1e`

[Artifact manifest](../evidence/batch-008-manifest.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
