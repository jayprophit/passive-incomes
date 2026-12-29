# OP-762 — Business valuation assumptions and sensitivity worksheet

**Build stage: prototype · original artifact**

Evaluate illustrative enterprise value ranges from user-entered annual adjusted earnings and hypothetical multiples.

[Original artifact](OP-762_Business_Valuation_Sensitivity.zip)

## First use

Open `index.html` locally and run `node test.cjs` for the supplied calculation examples.

One synthetic kernel example: earnings=20000, low=2, high=4, cash=5000, debt=10000 → lowEV=40000, highEV=80000, lowEquity=35000, highEquity=75000. Values are illustrative; full native compatibility is not established.

## Evidence and boundaries

Original package and applicable deterministic/functional checks passed; customer, rights, compatibility and actual delivery gates outstanding. Educational scenario or evidence administration only; no financial action, valuation opinion or regulatory determination. Native browser compatibility not fully qualified.

Original SHA-256: `5df945da1a1668ba662be9660c93d4cf3c8de1029e2fffef65bb82c4c32a3873`

[Artifact manifest](../evidence/batch-005-manifest.json) · [Recorded tests](../evidence/batch-005-package-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
