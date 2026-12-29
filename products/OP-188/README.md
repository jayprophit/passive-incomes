# OP-188 — Mileage tracker

**Build stage: prototype · original artifact**

List mileage by journey with a running total.

[Original artifact](OP-188_Shiftbook_Report_v0.1.0.zip)

## First use

Extract the ZIP. Run python3 report.py example.json and compare the output with expected.csv. For the browser version, open [Shiftbook](../OP-190/README.md) and choose Reports.

The two worked journeys total 23.9 miles. The planned journey stays out of the total.

## Evidence and boundaries

Shiftbook component for mileage tracker. Tested the extracted command and browser calculation against synthetic shifts. Physical device, independent, rights, customer and delivery checks remain open.

Original SHA-256: `396dc828c9d2dd600812e6a86d509c568bca0d76d4b586791aa8801df51a5ee5`

[Artifact manifest](../evidence/batch-shift013-manifest.json) · [Recorded tests](../evidence/batch-shift013-local-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
