# OP-185 — Annual earnings roll-up

**Build stage: prototype · original artifact**

Sum earnings by calendar year.

[Original artifact](OP-185_Shiftbook_Report_v0.1.0.zip)

## First use

Extract the ZIP. Run python3 report.py example.json and compare the output with expected.csv. For the browser version, open [Shiftbook](../OP-190/README.md) and choose Reports.

The 2026 total includes all the New Year overnight shift. Worked gross in 2027 is £144.00.

## Evidence and boundaries

Shiftbook component for annual earnings roll-up. Tested the extracted command and browser calculation against synthetic shifts. Physical device, independent, rights, customer and delivery checks remain open.

Original SHA-256: `013efc9552960ceb0f7b21434d97d7fbd19603f2d6e78ef091d7fd7848864710`

[Artifact manifest](../evidence/batch-shift013-manifest.json) · [Recorded tests](../evidence/batch-shift013-local-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
