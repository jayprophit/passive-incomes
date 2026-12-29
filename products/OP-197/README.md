# OP-197 — Shift planning dashboard

**Build stage: prototype · original artifact**

List planned shifts with time between bookings.

[Original artifact](OP-197_Shiftbook_Report_v0.1.0.zip)

## First use

Extract the ZIP. Run python3 report.py example.json and compare the output with expected.csv. For the browser version, open [Shiftbook](../OP-190/README.md) and choose Reports.

The planned 4 January shift follows the previous finish by 3,600 minutes. Its estimate is £187.00.

## Evidence and boundaries

Shiftbook component for shift planning dashboard. Tested the extracted command and browser calculation against synthetic shifts. Physical device, independent, rights, customer and delivery checks remain open.

Original SHA-256: `67c74ac435d32bf49cc15860f36c8f4bf21fd4ccd771635db8ca9867d04071cc`

[Artifact manifest](../evidence/batch-shift013-manifest.json) · [Recorded tests](../evidence/batch-shift013-local-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
