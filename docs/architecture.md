# Passive Incomes system architecture

## Purpose

One portfolio control plane for commercial opportunities, reusable assets, verified builds, existing repository citations and commercial release gates. Keep the original portfolio intact. Build new products in their canonical locations, not in duplicated source repositories. Sifdat remains retired.

## Logical architecture

```mermaid
flowchart LR
  A[Immutable portfolio snapshot] --> C[Catalogue generator]
  B[Append-only opportunities] --> C
  R[Build register: one row per ID] --> C
  C --> D[Generated master catalogue]
  C --> E[Export CSVs]
  C --> F[Status and build queue]
  P[Local product artifacts] --> V[Integrity verifier]
  X[External canonical repositories] --> R
  P --> R
  M[Evidence manifests] --> V
  A --> V
  C --> V
  V --> Q[Qualified prototype or release review]
```

| Layer | Canonical location | Responsibility |
|---|---|---|
| Source | `data/source/` | Original portfolio, fixed SHA-256 and row count |
| Intake | `data/extensions/` | New permanent IDs, same schema and provenance |
| Catalogue | `master/`, `data/passive-incomes-catalog.csv` | Generated discovery, market analysis, estimates and entry-level citations |
| Product library | `products/OP-NNN/` | Public deliverable, product README, version, usage and limitations |
| Evidence | `products/evidence/` | Batch manifests, SHA-256s, formula/test evidence and packaging validation |
| Portfolio control | `registry/built-products.csv` | Status, canonical implementation, artifact, builder and gate notes |
| Existing-asset audit | `registry/asset-audit-queue.csv` | Candidate source links; not evidence of functional implementation |
| Operational views | `registry/BUILD_STATUS.md`, `registry/BUILD_QUEUE.md`, `registry/build-queue.csv` | Generated progress and work routing |
| Build automation | `scripts/`, `tests/`, `.github/workflows/` | Deterministic indexing, product generation and independent structural checks |
| Documentation | `docs/` | Architecture, development process, evidence, market/repository lineage |

## Identity, dependencies and ownership

- The opportunity ID is the primary key; product titles are human-readable labels. Keep IDs stable even when categorisation changes.
- A local implementation has its permanent directory and an artifact link. A product derived from another repository cites its actual canonical path, pinned release/commit and evidence when available. A candidate repository is not enough to qualify a build.
- One implementation may support several opportunities. Bundles cite and reuse their component IDs and exact packaged versions; they are not counted as independent underlying builds.
- Poietek, Universal-Bridge and IDE-Workspace capabilities are candidates for Aetherius OS; verify migration rather than revive retired repositories. Other assets remain with their actual canonical owners.
- Avoid breaking the existing `master/` URL hierarchy. Planned taxonomy/path renames require explicit migration, provenance and updated links. New code and products must not be placed inside generated directories.

## Build and commercial stage gates

| Stage | Required evidence before promotion |
|---|---|
| idea | Source row and permanent ID |
| spec | Scoped product, user, accepted features, pricing hypothesis, rights and release gates |
| building | Implemented work and reproducible build location |
| prototype | Functional local artifact and recorded tests, explicit limitations |
| beta | Qualified real-user pilot, compatibility, security/privacy and relevant rights checks |
| built | All item-specific technical and applicable regulatory gates verified |
| released | Actual authorised delivery/checkout, pricing, licence, support and release evidence |
| blocked / archived | Reason and next steps or successor; preserve source and prior evidence |

Build stage is distinct from source commercial status, pricing hypothesis, market validation, paid sales and actual recurring revenue. Do not claim customer demand from download availability. The repository is public MIT; private commercial versions, customer records, secrets, protected third-party content, and sensitive evidence belong in separately authorised systems.

## Build and verification

```bash
python3 scripts/build_catalog.py
python3 scripts/verify_portfolio.py
python3 -m unittest discover -s tests -v
```

The generator does not erase existing product folders. The verifier checks source integrity, one-to-one source/catalogue/registry identities, source values, local artifact paths and manifest hashes, workbook containers, and bundle integrity. CI additionally detects stale generated files. The verifier does not execute proprietary external software, prove demand, establish Excel compatibility or grant commercial release; product-specific tests and evidence still apply.

## Future extensions

1. Independent per-product specifications, versioned qualification records, release receipts and dependencies when products grow.
2. Separate commercially sensitive sales and customer systems, linked only by authorised aggregate evidence.
3. A read-only web dashboard consuming the generated queue and registry; do not introduce a second status database.
4. Product-level CI for independently runnable code and approved integrations with the canonical engineering repositories.

## Expanded scope and crosswalk

The immutable 921-row source (742 opportunities) remains the foundation. Append-only extensions add 53 opportunities up to OP-795 as of 2026-12-29. [Coverage index](../registry/commercial-coverage.csv) maps original context, commercial subjects, asset classes and online business models onto existing opportunity IDs. [Build it deterministically](../scripts/build_coverage_register.py). This index is a reference taxonomy, not an independent build registry. Related financial tools are research/administration prototypes only. Batches 003–005 generation and evidence are under [products](../products/README.md).

[Commercial launch candidates](launch-candidates.md) distinguish a proposed paid offer, demonstrable artifact, compatibility, rights, customer evidence and actual delivery. Canonical links at spec stage are not prototypes. See [Batch 004 asset audit](batch-004-asset-audit.md).

[Local product-offer preview](../commercial/offer-previews/README.md) is a non-transactional, generated sales-preparation surface. It references eight actual prototype artifacts and checks exact-byte simulated delivery. No checkout, live payment, enterprise sales, marketing or customer records. [Offer generator](../scripts/build_pilot_offers.py).

The [product quality standard](product-quality-standard.md) is a cross-cutting editorial, evidence and delivery gate. The [quality register](../registry/product-quality-register.csv) is separate from authoritative build stage. The versioned delivery editions preserve published original workbook bytes and are not new opportunity IDs.

## Cross-platform architecture and product-specific stack

The [platform and full-stack delivery profiles](../quality/platform-support/README.md) identify every intended OS/device group, applicable architectural layer and alternative format, and distinguish planning from verified operation. Use responsive web/offline-first, local, native or hybrid choices as justified by the product; static artifacts should remain editable and portable. Preserve independent product and canonical repository ownership. The [matrix](../registry/platform-stack-matrix.csv) is generated from the authoritative portfolio and cannot promote build status.
