# OP-179 — Day and night shift tracker

**Build stage: prototype · original artifact**

Compare day and night shifts.

[Original artifact](OP-179_Shiftbook_Report_v0.1.0.zip)

## First use

Extract the ZIP. Run python3 report.py example.json and compare the output with expected.csv. For the browser version, open [Shiftbook](../OP-190/README.md) and choose Reports.

The night shift contributes 690 paid minutes. The day shift contributes 540 worked minutes.

## Evidence and boundaries

Shiftbook component for day and night shift tracker. Tested the extracted command and browser calculation against synthetic shifts. Physical device, independent, rights, customer and delivery checks remain open.

Original SHA-256: `97755a23710a8e2bbc5955624f199bfc780c8fcac60aecf5edf2173858f9e8ed`

[Artifact manifest](../evidence/batch-shift013-manifest.json) · [Recorded tests](../evidence/batch-shift013-local-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
