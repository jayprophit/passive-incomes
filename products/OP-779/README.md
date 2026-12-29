# OP-779 — Online community and membership operations manager

**Build stage: prototype · original artifact**

Membership tier, cohort and event operations manager.

[Original artifact](OP-779_Community_Membership_Operations.zip)

## First use

Copy the blank records from `templates/` to a private folder. The linked tables are `tiers.csv`, `events.csv`. Run `python validate.py example` before editing.

The included synthetic example checks required IDs, fields and links. Run `python report.py example` to inspect attendance by tier state. Results are entered records, not independent proof of rights, payment or compliance.

## Evidence and boundaries

Original package and applicable deterministic/functional checks passed; customer, rights, compatibility and actual delivery gates outstanding.

Original SHA-256: `2e80d7348ba81354eb6906a3c5b44fb5464b131e53c58727d7476137c550560a`

[Artifact manifest](../evidence/batch-005-manifest.json) · [Recorded tests](../evidence/batch-005-package-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
