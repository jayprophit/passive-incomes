# OP-176 — Adjustable hourly rates

**Build stage: prototype · original artifact**

Compare actual gross with an alternative hourly rate.

[Original artifact](OP-176_Shiftbook_Report_v0.1.0.zip)

## First use

Extract the ZIP. Run python3 report.py example.json --rate 20 and compare the output with expected.csv. For the browser version, open [Shiftbook](../OP-190/README.md) and choose Reports.

At £20 per hour, the overnight shift changes from £238.50 to £265.00. The other worked shift gains £36.00.

## Evidence and boundaries

Shiftbook component for adjustable hourly rates. Tested the extracted command and browser calculation against synthetic shifts. Physical device, independent, rights, customer and delivery checks remain open.

Original SHA-256: `87f2052e470d899d96df10e21f2d994f383304fd356618c233fa5c40216917ab`

[Artifact manifest](../evidence/batch-shift013-manifest.json) · [Recorded tests](../evidence/batch-shift013-local-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
