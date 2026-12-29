# OP-747 — Fixed-income duration and interest-rate sensitivity sandbox

**Build stage: prototype · original artifact**

Explore the linear price sensitivity implied by user-supplied modified duration and yield change.

[Original artifact](OP-747_Fixed_Income_Sensitivity.zip)

## First use

Open `index.html` locally and run `node test.cjs` for the supplied calculation examples.

One synthetic kernel example: value=1000, duration=5, shift=1 → changePct=-5, change=-50, scenario=950. Values are illustrative; full native compatibility is not established.

## Evidence and boundaries

Original package and applicable deterministic/functional checks passed; customer, rights, compatibility and actual delivery gates outstanding. Educational scenario or evidence administration only; no financial action, valuation opinion or regulatory determination. Native browser compatibility not fully qualified.

Original SHA-256: `8839026143c86dc7e67f225d7317302cadbf9c6c871ff5967b9390eace7eff8b`

[Artifact manifest](../evidence/batch-005-manifest.json) · [Recorded tests](../evidence/batch-005-package-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
