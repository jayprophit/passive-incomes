# OP-183 — Quarterly earnings roll-up

**Build stage: prototype · original artifact**

Sum earnings by calendar quarter.

[Original artifact](OP-183_Shiftbook_Report_v0.1.0.zip)

## First use

Extract the ZIP. Run python3 report.py example.json and compare the output with expected.csv. For the browser version, open [Shiftbook](../OP-190/README.md) and choose Reports.

The quarter starting 1 October 2026 contains the overnight shift. The next quarter has £144.00 worked.

## Evidence and boundaries

Shiftbook component for quarterly earnings roll-up. Tested the extracted command and browser calculation against synthetic shifts. Physical device, independent, rights, customer and delivery checks remain open.

Original SHA-256: `687d167f4e128579946012f35b10b19953a0199b82c9a7116b9bde0219e48a38`

[Artifact manifest](../evidence/batch-shift013-manifest.json) · [Recorded tests](../evidence/batch-shift013-local-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
