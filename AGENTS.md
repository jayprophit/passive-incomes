# Repository engineering instructions

Passive Incomes is the portfolio control plane and public product library. Do not treat the catalogue as a list of already-built or sale-ready products.

## Start work

1. Read `docs/architecture.md`, `registry/BUILD_QUEUE.md`, the opportunity record in `master/` and its row in `registry/built-products.csv`.
2. Check `registry/asset-audit-queue.csv` and repository lineage before building. Reuse a verified canonical implementation rather than duplicate an existing project. Never resurrect retired business brands or repositories merely to package something.
3. Identify the smallest standalone scope, actual customer workflow, acceptance criteria and item-specific rights, safety, security and release boundaries.

## Store and track work

- Permanent opportunity IDs are the primary key. Keep the original 921-row snapshot intact. Append new opportunity records in `data/extensions/` and retain provenance.
- Store public artifacts under `products/OP-NNN/` or cite the actual canonical repo/path and pinned version in the register. Bundles reuse existing components; capture the exact versions and hashes.
- Put tests and evidence in the appropriate product or batch manifest. Edit only the registry for build stage, not generated pages.
- Do not mark commercial release, independent verification, paid sales or customer validation without evidence. Report failed or missing checks. Never publish secrets, customer records, proprietary material or unauthorised third-party assets.

## Validate before publication

```bash
python3 scripts/build_catalog.py
python3 scripts/verify_portfolio.py
python3 -m unittest discover -s tests -v
```

Inspect the diff, validate product-specific tests, ensure previously published artifact hashes are unchanged, and preserve unrelated work. Use a fast-forward or reviewed integration; never force-push over another contributor. No additional paid expenditure or commercial deployment without separate authorisation. A prototype in this public repository is not a commercial release.
