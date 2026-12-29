# OP-746 — Bond maturity ladder and reinvestment planner

**Build stage: prototype · original artifact**

Bond maturity and redemption planning register.

[Original artifact](OP-746_Bond_Maturity_Ladder.zip)

## First use

Copy the blank records from `templates/` to a private folder. The linked tables are `issuers.csv`, `holdings.csv`. Run `python validate.py example` before editing.

The included synthetic example checks required IDs, fields and links. Run `python report.py example` to inspect nominal redemption by currency date. Results are entered records, not independent proof of rights, payment or compliance.

## Evidence and boundaries

Original package and applicable deterministic/functional checks passed; customer, rights, compatibility and actual delivery gates outstanding. Educational scenario or evidence administration only; no financial action, valuation opinion or regulatory determination.

Original SHA-256: `831f1faba49e76b3a18d8205d9e0a00a4f02f8645790f6bfd654586e77825e20`

[Artifact manifest](../evidence/batch-005-manifest.json) · [Recorded tests](../evidence/batch-005-package-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
