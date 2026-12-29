---
id: "OP-803"
title: "Appointment and booking manager (full-stack)"
record_type: "Opportunity / component"
division: "Business technology"
division_slug: "business-technology"
subject: "Small business productivity"
subject_slug: "small-business-productivity"
price_low: 9
price_high: 39
currency: "GBP"
billing_model: "per month"
launch_phase: "W3 Standalone software"
launch_wave: "W3"
development_estimate: "1–2 weeks"
launch_estimate: "2–4 weeks after validation"
adoption_after_launch: "6–18 months"
origin: "Passive Incomes — new original product"
commercial_status: "Not started"
readiness_evidence: "New opportunity; readiness not established"
target_customers: "Sole traders, salons, clinics, tutors and small service businesses"
market_segment: "Small business productivity"
first_revenue_route: "Paid pilot or first sale"
market_sizing_status: "Missing assumptions"
sector_evidence_ids: []
source_entry_id: "SRC-EXT-B8-20261229-008"
provenance: "2026-12-29 user-directed expansion: contracts, full-stack apps, images, audio, video and engineering blueprints"
trace_resolution: "New granular opportunity"
product_folder: "master/business-technology/small-business-productivity/op-803-appointment-and-booking-manager-full-stack/"
build_status: "prototype"
repository_built: "https://github.com/jayprophit/passive-incomes/tree/main/products/OP-803"
artifact_url: "https://github.com/jayprophit/passive-incomes/blob/main/products/OP-803/OP-803_Appointment_and_Booking_Manager_App.zip"
built_by: "Pi (AI-assisted)"
built_at: "2026-12-29"
build_notes: "Full-stack cross-platform PWA prototype: responsive HTML/CSS/JS frontend, Python stdlib JSON API, SQLite database, summary/export, Windows/macOS/Linux launchers, optional Docker blueprint; 2 DB-layer tests pass. HTTP/browser, auth/TLS, receipt attachments where applicable and commercial gates outstanding. v3.0.0 local production hardening added (optional Basic/Bearer auth, in-memory rate limit, security headers/CSP, TLS option, fail-closed startup validation, JSON restore CLI, production tests); external pen test/compliance/customer gates outstanding."
---

# OP-803 — Appointment and booking manager (full-stack)

[← Small business productivity](../README.md) · [← Business technology](../../README.md) · [Master index](../../../README.md)

**Division:** Business technology · **Subject:** Small business productivity · **Launch phase:** W3 Standalone software

**Product folder:** `master/business-technology/small-business-productivity/op-803-appointment-and-booking-manager-full-stack/`

## At a glance

| Field | Value |
|---|---|
| Opportunity ID | `OP-803` |
| Proposed price | £9–£39 per month |
| Billing model | per month |
| Development estimate | 1–2 weeks |
| Launch estimate | 2–4 weeks after validation |
| Adoption horizon after launch | 6–18 months |
| Launch phase | W3 Standalone software |
| Origin / canonical owner | Passive Incomes — new original product |
| Commercial status | Not started |
| Readiness / evidence | New opportunity; readiness not established |
| First revenue route | Paid pilot or first sale |

## Market opportunity

- **Target customers:** Sole traders, salons, clinics, tutors and small service businesses
- **Market segment:** Small business productivity
- **Opportunity scope:** Local-first full-stack PWA for services, clients and bookings with SQLite storage, JSON API, summary dashboard and export.
- **Sector evidence IDs:** —
- **Market capitalisation:** N/A — no listed equity
- **Product-specific market size:** Not researched; see sizing inputs
- **TAM / SAM / SOM (£/yr):** — / — / — — *Missing assumptions*

## Commercial assessment

**Pros / advantages**

> Runs locally on any Python-capable host; no third-party dependencies; portable data; responsive browser UI.

**Cons / risks**

> Prototype lacks authentication/TLS; no calendar sync or payments yet; browser/host testing required.

**Competitive alternatives**

> Calendly, Acuity, booking spreadsheets, salon software

## Validation and next action

- **Market validation action:** Test booking workflow with 5 service businesses; verify time saved and data export.
- **Next action:** Qualify browser/API routes, add auth/TLS before public hosting, test backup/restore.
- **Release gate / requirements:** Functional/DB tests; browser and OS/device qualification; auth/TLS before hosting; privacy and commercial gates.

## Provenance

| Field | Value |
|---|---|
| Source entry | `SRC-EXT-B8-20261229-008` |
| Original discussion / provenance | 2026-12-29 user-directed expansion: contracts, full-stack apps, images, audio, video and engineering blueprints |
| Trace resolution | New granular opportunity |

## Build tracker

| Field | Value |
|---|---|
| Build status | `prototype` |
| Repository built | <https://github.com/jayprophit/passive-incomes/tree/main/products/OP-803> |
| Artifact / app URL | <https://github.com/jayprophit/passive-incomes/blob/main/products/OP-803/OP-803_Appointment_and_Booking_Manager_App.zip> |
| Built by | Pi (AI-assisted) |
| Built at | 2026-12-29 |
| Notes | Full-stack cross-platform PWA prototype: responsive HTML/CSS/JS frontend, Python stdlib JSON API, SQLite database, summary/export, Windows/macOS/Linux launchers, optional Docker blueprint; 2 DB-layer tests pass. HTTP/browser, auth/TLS, receipt attachments where applicable and commercial gates outstanding. v3.0.0 local production hardening added (optional Basic/Bearer auth, in-memory rate limit, security headers/CSP, TLS option, fail-closed startup validation, JSON restore CLI, production tests); external pen test/compliance/customer gates outstanding. |

**Is this built?** Add the repository URL (and optional app URL) to
[`registry/built-products.csv`](../../../../registry/built-products.csv) and open a pull request,
or use the *Register a built item* issue template. Re-running `scripts/build_catalog.py`
updates this page.

## Citation

If this item is not yet built, cite the Passive Incomes catalogue record:

> Powell, J. *Passive Incomes* (catalogue item OP-803). https://github.com/jayprophit/passive-incomes

If you build it, replace that citation with the repository you created and record the URL above.
