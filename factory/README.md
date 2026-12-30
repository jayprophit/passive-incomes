# Universal product factory — bootstrap

Initial reusable factory layer for the 882-opportunity portfolio. It does not mass-generate low-quality products or claim commercial readiness.

## Pushed now
- **882-opportunity lifecycle audit snapshot:** `registry/opportunity-lifecycle.csv.gz` (gzip CSV; columns: opportunity_id, product_family, build_status, lifecycle_stage, browser_qualified, independently_qualified, actual_revenue_gbp, artifact_present, manifest_matched). Conservative stages: 696 discovered, 2 requirements-registered, 184 prototype-built; 0 independently qualified, 0 commercial releases, £0 actual revenue.
- **Factory expansion pack:** `factory/factory-expansion-pack.tar.xz` — compressed pack containing the 17 scaffold files: factory README, 18 product-family catalogues, 16 measurable quality gates, docs, decentralised product-manifest schema/Nostr template, international commercial template, shared full-stack references, audit generator and manifest builder.

## Extract the pack
```sh
tar -xJf factory/factory-expansion-pack.tar.xz
```

## Important status
- Product family assignment and lifecycle records are conservative generated mappings requiring review.
- No product is independently qualified, commercially packaged, distributed or revenue-generating.
- No keys/signing/broadcast/blockchain writes, payments, subscriptions, listings, custody or customer wallets.
- The expanded loose files and CI workflow run are staged in the overlay; GitHub Actions hosted runners were queued for this repository at push time. The compressed pack preserves all 17 scaffold files in git until the expansion workflow runs.
