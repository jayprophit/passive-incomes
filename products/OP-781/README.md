# OP-781 — Online course production and licensing manager

**Build stage: prototype · original artifact**

Online course module, lesson and licensing review register.

[Original artifact](OP-781_Course_Production_Licensing.zip)

## First use

Copy the blank records from `templates/` to a private folder. The linked tables are `modules.csv`, `lessons.csv`. Run `python validate.py example` before editing.

The included synthetic example checks required IDs, fields and links. Run `python report.py example` to inspect planned minutes by module rights. Results are entered records, not independent proof of rights, payment or compliance.

## Evidence and boundaries

Original package and applicable deterministic/functional checks passed; customer, rights, compatibility and actual delivery gates outstanding.

Original SHA-256: `ee183d3bce687b16abee56d3efacdd784410a3902c422d968196461bbd64f455`

[Artifact manifest](../evidence/batch-005-manifest.json) · [Recorded tests](../evidence/batch-005-package-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
