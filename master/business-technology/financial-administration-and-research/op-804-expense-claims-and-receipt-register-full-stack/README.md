---
id: "OP-804"
title: "Expense claims and receipt register (full-stack)"
record_type: "Opportunity / component"
division: "Business technology"
division_slug: "business-technology"
subject: "Financial administration and research"
subject_slug: "financial-administration-and-research"
price_low: 5
price_high: 19
currency: "GBP"
billing_model: "per month"
launch_phase: "W3 Standalone software"
launch_wave: "W3"
development_estimate: "3–7 days"
launch_estimate: "1–2 weeks after validation"
adoption_after_launch: "6–18 months"
origin: "Passive Incomes — new original product"
commercial_status: "Not started"
readiness_evidence: "New opportunity; readiness not established"
target_customers: "Small firms, contractors and finance administrators"
market_segment: "Financial administration and research"
first_revenue_route: "Paid pilot or first sale"
market_sizing_status: "Missing assumptions"
sector_evidence_ids: []
source_entry_id: "SRC-EXT-B8-20261229-009"
provenance: "2026-12-29 user-directed expansion: contracts, full-stack apps, images, audio, video and engineering blueprints"
trace_resolution: "New granular opportunity"
product_folder: "master/business-technology/financial-administration-and-research/op-804-expense-claims-and-receipt-register-full-stack/"
build_status: "prototype"
repository_built: "https://github.com/jayprophit/passive-incomes/tree/main/products/OP-804"
artifact_url: "https://github.com/jayprophit/passive-incomes/blob/main/products/OP-804/OP-804_Expense_Claims_and_Receipt_Register_App.zip"
built_by: "Pi (AI-assisted)"
built_at: "2026-12-29"
build_notes: "Full-stack cross-platform PWA prototype: responsive HTML/CSS/JS frontend, Python stdlib JSON API, SQLite database, summary/export, Windows/macOS/Linux launchers, optional Docker blueprint; 2 DB-layer tests pass. HTTP/browser, auth/TLS, receipt attachments where applicable and commercial gates outstanding. v3.0.0 local production hardening added (optional Basic/Bearer auth, in-memory rate limit, security headers/CSP, TLS option, fail-closed startup validation, JSON restore CLI, production tests); external pen test/compliance/customer gates outstanding."
---

# OP-804 — Expense claims and receipt register (full-stack)

[← Financial administration and research](../README.md) · [← Business technology](../../README.md) · [Master index](../../../README.md)

**Division:** Business technology · **Subject:** Financial administration and research · **Launch phase:** W3 Standalone software

**Product folder:** `master/business-technology/financial-administration-and-research/op-804-expense-claims-and-receipt-register-full-stack/`

## At a glance

| Field | Value |
|---|---|
| Opportunity ID | `OP-804` |
| Proposed price | £5–£19 per month |
| Billing model | per month |
| Development estimate | 3–7 days |
| Launch estimate | 1–2 weeks after validation |
| Adoption horizon after launch | 6–18 months |
| Launch phase | W3 Standalone software |
| Origin / canonical owner | Passive Incomes — new original product |
| Commercial status | Not started |
| Readiness / evidence | New opportunity; readiness not established |
| First revenue route | Paid pilot or first sale |

## Market opportunity

- **Target customers:** Small firms, contractors and finance administrators
- **Market segment:** Financial administration and research
- **Opportunity scope:** Local-first full-stack PWA for staff, expense claims, categories, receipt references, approval status and totals, with SQLite and JSON export.
- **Sector evidence IDs:** —
- **Market capitalisation:** N/A — no listed equity
- **Product-specific market size:** Not researched; see sizing inputs
- **TAM / SAM / SOM (£/yr):** — / — / — — *Missing assumptions*

## Commercial assessment

**Pros / advantages**

> Simple local expense capture; portable SQLite; no external dependencies; clear approval summary.

**Cons / risks**

> Prototype lacks auth/TLS; not accounting/tax software; receipt attachments not implemented; needs browser testing.

**Competitive alternatives**

> Expensify, accounting software, spreadsheets

## Validation and next action

- **Market validation action:** Test with 3–5 small firms; verify totals and approval workflow; check data export.
- **Next action:** Qualify HTTP/browser routes, add attachments/backup plan, security review.
- **Release gate / requirements:** Functional/DB tests; browser/OS qualification; auth/TLS before hosting; no tax/accounting advice claims; commercial gates.

## Provenance

| Field | Value |
|---|---|
| Source entry | `SRC-EXT-B8-20261229-009` |
| Original discussion / provenance | 2026-12-29 user-directed expansion: contracts, full-stack apps, images, audio, video and engineering blueprints |
| Trace resolution | New granular opportunity |

## Build tracker

| Field | Value |
|---|---|
| Build status | `prototype` |
| Repository built | <https://github.com/jayprophit/passive-incomes/tree/main/products/OP-804> |
| Artifact / app URL | <https://github.com/jayprophit/passive-incomes/blob/main/products/OP-804/OP-804_Expense_Claims_and_Receipt_Register_App.zip> |
| Built by | Pi (AI-assisted) |
| Built at | 2026-12-29 |
| Notes | Full-stack cross-platform PWA prototype: responsive HTML/CSS/JS frontend, Python stdlib JSON API, SQLite database, summary/export, Windows/macOS/Linux launchers, optional Docker blueprint; 2 DB-layer tests pass. HTTP/browser, auth/TLS, receipt attachments where applicable and commercial gates outstanding. v3.0.0 local production hardening added (optional Basic/Bearer auth, in-memory rate limit, security headers/CSP, TLS option, fail-closed startup validation, JSON restore CLI, production tests); external pen test/compliance/customer gates outstanding. |

**Is this built?** Add the repository URL (and optional app URL) to
[`registry/built-products.csv`](../../../../registry/built-products.csv) and open a pull request,
or use the *Register a built item* issue template. Re-running `scripts/build_catalog.py`
updates this page.

## Citation

If this item is not yet built, cite the Passive Incomes catalogue record:

> Powell, J. *Passive Incomes* (catalogue item OP-804). https://github.com/jayprophit/passive-incomes

If you build it, replace that citation with the repository you created and record the URL above.
