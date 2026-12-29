# OP-789 — Digital royalty and licensing income statement tracker

**Build stage: prototype · original artifact**

Royalty and licensing income statement reconciliation register.

[Original artifact](OP-789_Royalty_Income_Statement.zip)

## First use

Copy the blank records from `templates/` to a private folder. The linked tables are `licences.csv`, `statements.csv`. Run `python validate.py example` before editing.

The included synthetic example checks required IDs, fields and links. Run `python report.py example` to inspect gross, deductions, cash received. Results are entered records, not independent proof of rights, payment or compliance.

## Evidence and boundaries

Original package and applicable deterministic/functional checks passed; customer, rights, compatibility and actual delivery gates outstanding.

Original SHA-256: `c2c35856df91280d770932dd616849935002669795c1d0654259b0aab07f1c49`

[Artifact manifest](../evidence/batch-005-manifest.json) · [Recorded tests](../evidence/batch-005-package-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
