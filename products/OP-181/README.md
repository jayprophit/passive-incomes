# OP-181 — Weekly earnings roll-up

**Build stage: prototype · original artifact**

Sum earnings by Monday-start week.

[Original artifact](OP-181_Shiftbook_Report_v0.1.0.zip)

## First use

Extract the ZIP. Run python3 report.py example.json and compare the output with expected.csv. For the browser version, open [Shiftbook](../OP-190/README.md) and choose Reports.

The week starting 28 December totals £382.50 worked. The next week has £187.00 planned.

## Evidence and boundaries

Shiftbook component for weekly earnings roll-up. Tested the extracted command and browser calculation against synthetic shifts. Physical device, independent, rights, customer and delivery checks remain open.

Original SHA-256: `9a056278c25e462ad7d605b71ed8bd94163a765a7b4001d67e5758580f3f773f`

[Artifact manifest](../evidence/batch-shift013-manifest.json) · [Recorded tests](../evidence/batch-shift013-local-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
