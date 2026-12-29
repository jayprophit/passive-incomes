# OP-776 — Advertising and creator revenue reconciliation dashboard

**Build stage: prototype · original artifact**

Compare reported gross income, adjustments, payments and expenses for one currency and period.

[Original artifact](OP-776_Creator_Advertising_Reconciliation.zip)

## First use

Open `index.html` locally and run `node test.cjs` for the supplied calculation examples.

One synthetic kernel example: gross=300, fees=25, refunds=5, paid=240, expense=30 → net=270, difference=30, contribution=240. Values are illustrative; full native compatibility is not established.

## Evidence and boundaries

Original package and applicable deterministic/functional checks passed; customer, rights, compatibility and delivery gates outstanding. Illustrative calculation, no external execution; native browser compatibility not fully qualified.

Original SHA-256: `fce9b47e645000ca4a7b203474bba37ada9749e5a0fc630d5546a7a636e37c36`

[Artifact manifest](../evidence/batch-004-manifest.json) · [Recorded tests](../evidence/batch-004-package-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
