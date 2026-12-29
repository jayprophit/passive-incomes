# OP-184 — Four-month earnings roll-up

**Build stage: prototype · original artifact**

Sum earnings by four-month period starting in January, May or September.

[Original artifact](OP-184_Shiftbook_Report_v0.1.0.zip)

## First use

Extract the ZIP. Run python3 report.py example.json and compare the output with expected.csv. For the browser version, open [Shiftbook](../OP-190/README.md) and choose Reports.

The September to December period contains £238.50. The January to April period has £144.00 worked.

## Evidence and boundaries

Shiftbook component for four-month earnings roll-up. Tested the extracted command and browser calculation against synthetic shifts. Physical device, independent, rights, customer and delivery checks remain open.

Original SHA-256: `5dac15f1b14045bb2b5bc8db19ca496626fe62359c4e583466b4866d9bdc1d30`

[Artifact manifest](../evidence/batch-shift013-manifest.json) · [Recorded tests](../evidence/batch-shift013-local-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
