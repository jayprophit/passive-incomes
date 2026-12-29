# OP-182 — Monthly earnings roll-up

**Build stage: prototype · original artifact**

Sum earnings by calendar month.

[Original artifact](OP-182_Shiftbook_Report_v0.1.0.zip)

## First use

Extract the ZIP. Run python3 report.py example.json and compare the output with expected.csv. For the browser version, open [Shiftbook](../OP-190/README.md) and choose Reports.

December shows £238.50 worked. January shows £144.00 worked and £187.00 planned.

## Evidence and boundaries

Shiftbook component for monthly earnings roll-up. Tested the extracted command and browser calculation against synthetic shifts. Physical device, independent, rights, customer and delivery checks remain open.

Original SHA-256: `366e4fc5ddf5b7ae82e1b56f4a373a684c3176eac793daf7aee6fc05efc8789b`

[Artifact manifest](../evidence/batch-shift013-manifest.json) · [Recorded tests](../evidence/batch-shift013-local-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
