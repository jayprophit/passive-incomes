# OP-782 — Print-on-demand supplier and design SKU manager

**Build stage: prototype · original artifact**

Print-on-demand design SKU, supplier quote and sample-review register.

[Original artifact](OP-782_Print_On_Demand_Operations.zip)

## First use

Copy the blank records from `templates/` to a private folder. The linked tables are `designs.csv`, `quotes.csv`. Run `python validate.py example` before editing.

The included synthetic example checks required IDs, fields and links. Run `python report.py example` to inspect quoted item cost, quoted freight. Results are entered records, not independent proof of rights, payment or compliance.

## Evidence and boundaries

Original package and applicable deterministic/functional checks passed; customer, rights, compatibility and actual delivery gates outstanding.

Original SHA-256: `2599e0f53f25c1f64c448f768713eac2ada440cdf6d0a248bcceb76688449e77`

[Artifact manifest](../evidence/batch-005-manifest.json) · [Recorded tests](../evidence/batch-005-package-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
