# OP-783 — Supplier-fulfilled ecommerce operations toolkit

**Build stage: prototype · original artifact**

Supplier fulfilled ecommerce SKU and synthetic order workflow tracker.

[Original artifact](OP-783_Supplier_Fulfilled_Ecommerce.zip)

## First use

Copy the blank records from `templates/` to a private folder. The linked tables are `suppliers.csv`, `orders.csv`. Run `python validate.py example` before editing.

The included synthetic example checks required IDs, fields and links. Run `python report.py example` to inspect order count by state, recorded supplier cost. Results are entered records, not independent proof of rights, payment or compliance.

## Evidence and boundaries

Original package and applicable deterministic/functional checks passed; customer, rights, compatibility and actual delivery gates outstanding.

Original SHA-256: `83c36cb4b71e615cc1bb218b3d7236fee4b424394319e7b181e08f96ff621e64`

[Artifact manifest](../evidence/batch-005-manifest.json) · [Recorded tests](../evidence/batch-005-package-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
