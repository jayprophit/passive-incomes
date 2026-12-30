# OP-126 — Energy use and solar assessment calculators

**Build stage: prototype · original artifact**

Local electrical-demand and solar scenario calculator with editable appliance groups, browser and SQLite modes and CSV export.

[Original artifact](OP-126_FieldEnergy_Scenario_Calculator.zip)

## First use

Open standalone.html in a modern browser; for the SQLite archive, use Python 3.10+ and run python server.py --port 8766, then visit http://127.0.0.1:8766. Stop with Ctrl+C. Example inputs are fictional.

Try the included example: demand 180 kWh and generation 129.6 kWh over 30 days. Edit one load and recalculate; save, reload or export to CSV.

## Evidence and boundaries

Local Linux Python and JavaScript calculation parity, actual HTTP archive/restart/delete. The model uses entered assumptions, not measured energy, actual self-consumption or a generation forecast. Actual device-browser interactions and remote hosting remain unqualified. Product-specific rights, customer and commercial-delivery qualification outstanding.

Original SHA-256: `6fbd84e9fdf91dd638e615b9ac37beeb431231ec4db546941ad132823a7580e2`

[Artifact manifest](../evidence/batch-design018-manifest.json) · [Recorded tests](../evidence/batch-design018-native-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
