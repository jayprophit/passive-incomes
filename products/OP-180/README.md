# OP-180 — Overtime calculator

**Build stage: prototype · original artifact**

Separate overtime minutes and the extra pay above flat time.

[Original artifact](OP-180_Shiftbook_Report_v0.1.0.zip)

## First use

Extract the ZIP. Run python3 report.py example.json and compare the output with expected.csv. For the browser version, open [Shiftbook](../OP-190/README.md) and choose Reports.

The overnight shift has £207.00 flat pay and a £31.50 premium. The flat-rate day shift has no premium.

## Evidence and boundaries

Shiftbook component for overtime calculator. Tested the extracted command and browser calculation against synthetic shifts. Physical device, independent, rights, customer and delivery checks remain open.

Original SHA-256: `b90fe003944f8f1b2e5b2a2427d1b55b5fb8208648c9e638a2c1fd52e89411c0`

[Artifact manifest](../evidence/batch-shift013-manifest.json) · [Recorded tests](../evidence/batch-shift013-local-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
