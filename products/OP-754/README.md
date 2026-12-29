# OP-754 — Mortgage amortisation and repayment scenario explorer

**Build stage: prototype · original artifact**

Explore a constant nominal rate and level repayments.

[Original artifact](OP-754_Mortgage_Repayment_Scenario.zip)

## First use

Open `index.html` locally and run `node test.cjs` for the supplied calculation examples.

One synthetic kernel example: principal=12000, rate=0, months=12 → monthly=1000, total=12000, interest=0. Values are illustrative; full native compatibility is not established.

## Evidence and boundaries

Original package and applicable deterministic/functional checks passed; customer, rights, compatibility and delivery gates outstanding. Illustrative calculation, no external execution; native browser compatibility not fully qualified.

Original SHA-256: `2b5f7fe677dd748813281c1f8543e147177b1c01f4c80b9d4c808134111e17cc`

[Artifact manifest](../evidence/batch-004-manifest.json) · [Recorded tests](../evidence/batch-004-package-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
