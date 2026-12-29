# OP-819 — Pay-per-query dataset API starter (full-stack)

**Build stage: prototype · original artifact**

Pay-per-query dataset API starter (Python stdlib + SQLite metering).

[Original artifact](OP-819_Pay_Per_Query_Dataset_API_Starter.zip)

## First use

Extract the ZIP and read api/README.md; run python3 api/server.py --host 127.0.0.1 --port 8085, then query with the X-API-Key header using the sample CSV.

API/SQLite metering prototype; tests included. No production auth/TLS/rate limits/billing and sample data only; security/legal/customer gates outstanding.

## Evidence and boundaries

Full-stack API starter prototype: Python stdlib HTTP server, SQLite API-key metering, sample CSV, static docs and DB tests. No production auth/TLS/rate limits/billing; no real dataset; security/legal/customer gates outstanding.

Original SHA-256: `0748fd32bc05e1438a65e9f76600c25e1018739c750d48ae0193a83a4b0e57a8`

[Artifact manifest](../evidence/batch-009-manifest.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
