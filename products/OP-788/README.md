# OP-788 — Domain name and website asset register

**Build stage: prototype · original artifact**

Website and domain inventory with renewal and cost records.

[Original artifact](OP-788_Domain_Website_Asset_Register.zip)

## First use

Copy the blank records from `templates/` to a private folder. The linked tables are `assets.csv`, `renewals.csv`. Run `python validate.py example` before editing.

The included synthetic example checks required IDs, fields and links. Run `python report.py example` to inspect estimated cost by due currency. Results are entered records, not independent proof of rights, payment or compliance.

## Evidence and boundaries

Original package and applicable deterministic/functional checks passed; customer, rights, compatibility and actual delivery gates outstanding.

Original SHA-256: `b0ae48c6f611b8fc44abc10289351c7932c26186b77433155b1dbc92493e3f40`

[Artifact manifest](../evidence/batch-005-manifest.json) · [Recorded tests](../evidence/batch-005-package-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
