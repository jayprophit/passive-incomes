# OP-299 — Material quantity calculator

**Build stage: prototype · original artifact**

Local-first full-stack rectangular area and whole-pack estimator with editable quantity groups, waste allowance, CSV export and SQLite archive.

[Original artifact](OP-299_FieldMeasure_Surface_Material_Estimator.zip)

## First use

Open standalone.html in a modern browser, or run python server.py --port 8768 in the extracted folder using Python 3.10+ and open http://127.0.0.1:8768. Stop with Ctrl+C. Browser file storage may depend on browser settings.

The synthetic 4 m × 3 m room with 10% waste and 2 m² per pack produces 13.2 m² required and 7 whole packs.

## Evidence and boundaries

Actual Python/JS exact arithmetic parity and local HTTP SQLite create/list/restart/delete tested on Linux. Area-only approximation, not a cutting layout, structural design or procurement order. Physical device and remote hosting not qualified. Product-specific rights, customer and commercial delivery qualification outstanding.

Original SHA-256: `26e3f916b8e2354634ae087ae476dcf3a98263d49bf4b5f38d379590c31b8acd`

[Artifact manifest](../evidence/batch-design019-manifest.json) · [Recorded tests](../evidence/batch-design019-native-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
