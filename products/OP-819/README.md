# OP-819 — Pay-per-query dataset API starter (full-stack)

**Build stage: prototype · original artifact**

Pay-per-query dataset API starter (Python stdlib + SQLite metering).

[Original artifact](OP-819_Pay_Per_Query_Dataset_API_Starter.zip)

## First use

Extract the ZIP and read api/README.md; run python3 api/server.py --host 127.0.0.1 --port 8085, then query with the X-API-Key header using the sample CSV.

API/SQLite metering prototype; tests included. No production auth/TLS/rate limits/billing and sample data only; security/legal/customer gates outstanding.

## Evidence and boundaries

Full-stack API starter prototype: Python stdlib HTTP server, SQLite API-key metering, sample CSV, static docs and DB tests. No production auth/TLS/rate limits/billing; no real dataset; security/legal/customer gates outstanding. v3.0.0 local production hardening added (optional Basic/Bearer auth, in-memory rate limit, security headers/CSP, TLS option, fail-closed startup validation, JSON restore CLI, production tests); external pen test/compliance/customer gates outstanding.

Original SHA-256: `939587a0b6d10e7e9000470e08f3f91c6cff004be0b5a61b0d914a668e9ef9b9`

[Artifact manifest](../evidence/batch-009-manifest.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
