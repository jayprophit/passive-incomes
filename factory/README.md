# Universal Product Factory (initial scaffolding)

**Status:** initial reusable factory infrastructure added 2026-12-30. It does not mass-generate products and does not claim commercial readiness, independent qualification or revenue.

## Purpose
Turn registered opportunities into appropriate deliverables without rebuilding every product manually:
- choose the right **product family** and formats;
- reuse eligible shared components (full-stack modules, templates, generators);
- require measurable **quality gates** and evidence;
- record lifecycle status and blockers;
- keep conventional delivery primary, with optional decentralised/Nostr and blockchain evidence.

## Structure
- `product-families.csv` — 18 product families, deliverable formats, build routes and required gates.
- `decentralised/` — product manifest schema, unsigned Nostr event template and boundary rules. No keys, signing, broadcasting, custody or wallet requirement for customers.
- `international/` — commercial configuration template for region, language, currency, tax, organisation type and compliance fields. Values are placeholders, not verified tax/legal data.
- `shared/fullstack/` — extraction note and canonical shared component location for auth/rate-limit/restore/API patterns used by OP-881/OP-882.

## Factory rules
1. A product must have a real purpose, defined audience and useful formats; do not create superficial count-inflating variants.
2. Standalone documents, CAD, media and templates do **not** get unnecessary servers. Full-stack applies where frontend/API/data are needed.
3. Reuse only verified components; never copy AGPL/proprietary code into MIT repository without licence review.
4. Mark every claim: verified fact, estimate, hypothesis or missing information. No fabricated market sizes, sales or revenue.
5. Commercial packaging, external listing, payments, subscriptions and paid services require separate authorisation and review.
6. Customers must not need cryptocurrency or a wallet for ordinary purchases.
7. Public ledgers must never contain private customer data, credentials or sensitive financial records.
8. Each deliverable needs an evidence manifest (SHA-256, size, licence, test/qualification links) before commercial claims.

## Useful commands
- Regenerate portfolio reconciliation: `python3 scripts/build_factory_audit.py`
- Regenerate product manifest for a product: `python3 scripts/build_product_manifest.py <OP-ID>` (see `factory/decentralised/README.md`)
