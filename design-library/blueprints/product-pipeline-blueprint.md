# Blueprint — from catalogue ID to qualified product

![Product lifecycle schematic](../schematics/product-lifecycle.svg)

1. **Select catalogue ID(s)** from `master/<category>/<subject>/<product>/README.md` and check the target buyer, validation action and release gate.
2. **Decide the product form** (multiple choices): workbook, template pack, asset pack, full-stack app, or service.
3. **Write a product blueprint** from [`templates/product-blueprint-template.md`](../templates/product-blueprint-template.md).
4. **Generate / build** with an original generator script where possible; keep source in `scripts/`.
5. **Validate structurally** (XML/JSON/ZIP/WAV/PNG/STL/DXF, DB tests) and manually on target platforms.
6. **Package** under `products/<OP-ID>/` with README, licence, manifest/evidence and compatibility notes.
7. **Register** in `registry/built-products.csv` as `prototype`; rerun `build_catalog.py` and `build_coverage.py`.
8. **Gather demand evidence** (interviews, paid pilot) before any `built`/`released` status.
9. **Release properly**: checkout, delivery, refund, support, privacy, terms and platform tests.
10. **Measure and iterate**; expand only the product family that shows pull.
