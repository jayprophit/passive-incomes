---
id: "OP-819"
title: "Pay-per-query dataset API starter (full-stack)"
record_type: "Opportunity / component"
division: "Software"
division_slug: "software"
subject: "Developer tools"
subject_slug: "developer-tools"
price_low: 9
price_high: 29
currency: "GBP"
billing_model: "per month"
launch_phase: "W3 Standalone software"
launch_wave: "W3"
development_estimate: "3–10 days"
launch_estimate: "2–4 weeks after validation"
adoption_after_launch: "12–36 months"
origin: "Passive Incomes — new original product"
commercial_status: "Not started"
readiness_evidence: "New opportunity; readiness not established"
target_customers: "Developers, publishers and data owners"
market_segment: "Developer tools"
first_revenue_route: "Paid pilot or first sale"
market_sizing_status: "Missing assumptions"
sector_evidence_ids: []
source_entry_id: "SRC-EXT-B9-20261229-004"
provenance: "2026-12-29 user-directed expansion: validation, live-data/commercialisation, data/API licensing, DePIN, automation templates, localisation, agents and build-once publishing"
trace_resolution: "New granular opportunity"
product_folder: "master/software/developer-tools/op-819-pay-per-query-dataset-api-starter-full-stack/"
build_status: "prototype"
repository_built: "https://github.com/jayprophit/passive-incomes/tree/main/products/OP-819"
artifact_url: "https://github.com/jayprophit/passive-incomes/blob/main/products/OP-819/OP-819_Pay_Per_Query_Dataset_API_Starter.zip"
built_by: "Pi (AI-assisted)"
built_at: "2026-12-29"
build_notes: "Full-stack API starter prototype: Python stdlib HTTP server, SQLite API-key metering, sample CSV, static docs and DB tests. No production auth/TLS/rate limits/billing; no real dataset; security/legal/customer gates outstanding. v3.0.0 local production hardening added (optional Basic/Bearer auth, in-memory rate limit, security headers/CSP, TLS option, fail-closed startup validation, JSON restore CLI, production tests); external pen test/compliance/customer gates outstanding."
---

# OP-819 — Pay-per-query dataset API starter (full-stack)

[← Developer tools](../README.md) · [← Software](../../README.md) · [Master index](../../../README.md)

**Division:** Software · **Subject:** Developer tools · **Launch phase:** W3 Standalone software

**Product folder:** `master/software/developer-tools/op-819-pay-per-query-dataset-api-starter-full-stack/`

## At a glance

| Field | Value |
|---|---|
| Opportunity ID | `OP-819` |
| Proposed price | £9–£29 per month |
| Billing model | per month |
| Development estimate | 3–10 days |
| Launch estimate | 2–4 weeks after validation |
| Adoption horizon after launch | 12–36 months |
| Launch phase | W3 Standalone software |
| Origin / canonical owner | Passive Incomes — new original product |
| Commercial status | Not started |
| Readiness / evidence | New opportunity; readiness not established |
| First revenue route | Paid pilot or first sale |

## Market opportunity

- **Target customers:** Developers, publishers and data owners
- **Market segment:** Developer tools
- **Opportunity scope:** Python standard-library HTTP API with SQLite request metering, API keys, sample dataset, static docs page and tests.
- **Sector evidence IDs:** —
- **Market capitalisation:** N/A — no listed equity
- **Product-specific market size:** Not researched; see sizing inputs
- **TAM / SAM / SOM (£/yr):** — / — / — — *Missing assumptions*

## Commercial assessment

**Pros / advantages**

> Demonstrates metered data access; no third-party dependencies; portable SQLite.

**Cons / risks**

> Prototype has no production auth/rate limiting/TLS; no live billing integration; sample data only.

**Competitive alternatives**

> Dataset marketplaces, API gateways, RapidAPI, custom backends

## Validation and next action

- **Market validation action:** Test metering and key validation locally; review pricing and API terms with potential users.
- **Next action:** Build API starter with tests and docs; add metering report.
- **Release gate / requirements:** Functional/DB tests; security/TLS/rate-limit review; customer and delivery gates.

## Provenance

| Field | Value |
|---|---|
| Source entry | `SRC-EXT-B9-20261229-004` |
| Original discussion / provenance | 2026-12-29 user-directed expansion: validation, live-data/commercialisation, data/API licensing, DePIN, automation templates, localisation, agents and build-once publishing |
| Trace resolution | New granular opportunity |

## Build tracker

| Field | Value |
|---|---|
| Build status | `prototype` |
| Repository built | <https://github.com/jayprophit/passive-incomes/tree/main/products/OP-819> |
| Artifact / app URL | <https://github.com/jayprophit/passive-incomes/blob/main/products/OP-819/OP-819_Pay_Per_Query_Dataset_API_Starter.zip> |
| Built by | Pi (AI-assisted) |
| Built at | 2026-12-29 |
| Notes | Full-stack API starter prototype: Python stdlib HTTP server, SQLite API-key metering, sample CSV, static docs and DB tests. No production auth/TLS/rate limits/billing; no real dataset; security/legal/customer gates outstanding. v3.0.0 local production hardening added (optional Basic/Bearer auth, in-memory rate limit, security headers/CSP, TLS option, fail-closed startup validation, JSON restore CLI, production tests); external pen test/compliance/customer gates outstanding. |

**Is this built?** Add the repository URL (and optional app URL) to
[`registry/built-products.csv`](../../../../registry/built-products.csv) and open a pull request,
or use the *Register a built item* issue template. Re-running `scripts/build_catalog.py`
updates this page.

## Citation

If this item is not yet built, cite the Passive Incomes catalogue record:

> Powell, J. *Passive Incomes* (catalogue item OP-819). https://github.com/jayprophit/passive-incomes

If you build it, replace that citation with the repository you created and record the URL above.
