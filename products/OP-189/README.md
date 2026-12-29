# OP-189 — Vehicle fuel expense register

**Build stage: prototype · original artifact**

Reconcile fuel spend by date and site.

[Original artifact](OP-189_Shiftbook_Report_v0.1.0.zip)

## First use

Extract the ZIP. Run python3 report.py example.json and compare the output with expected.csv. For the browser version, open [Shiftbook](../OP-190/README.md) and choose Reports.

Only the £32.00 West yard fuel payment appears. The zero-spend shift produces no purchase.

## Evidence and boundaries

Shiftbook component for vehicle fuel expense register. Tested the extracted command and browser calculation against synthetic shifts. Physical device, independent, rights, customer and delivery checks remain open.

Original SHA-256: `f90428a5e50b638ec091cdb40a2e68eb1eee87792f071b1be7e4691ffb55718d`

[Artifact manifest](../evidence/batch-shift013-manifest.json) · [Recorded tests](../evidence/batch-shift013-local-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
