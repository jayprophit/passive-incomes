# OP-177 — Adjustable 10-hour and 12-hour shifts

**Build stage: prototype · original artifact**

Compare 10-hour and 12-hour shifts with the same break and terms.

[Original artifact](OP-177_Shiftbook_Report_v0.1.0.zip)

## First use

Extract the ZIP. Run python3 report.py example.json and compare the output with expected.csv. For the browser version, open [Shiftbook](../OP-190/README.md) and choose Reports.

The first start at 19:00 gives 05:00 and 07:00 next-day finishes. The half-hour break applies to both.

## Evidence and boundaries

Shiftbook component for adjustable 10-hour and 12-hour shifts. Tested the extracted command and browser calculation against synthetic shifts. Physical device, independent, rights, customer and delivery checks remain open.

Original SHA-256: `d67057f5b55f7ef8805605768c42c85483596fda9b49d80d41ea63e605ea843c`

[Artifact manifest](../evidence/batch-shift013-manifest.json) · [Recorded tests](../evidence/batch-shift013-local-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
