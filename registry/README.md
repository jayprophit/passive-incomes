# Portfolio control and build registry

`built-products.csv` is where the catalogue becomes a living index.

Every opportunity has exactly one row here; new opportunities start at `Build status = idea`. See [live build status](BUILD_STATUS.md), [public artifacts](../products/README.md), and the [existing-asset audit queue](asset-audit-queue.csv) (reported origins are candidates, not evidence of completed builds). When a product is built (or scoped, tested, released, blocked or archived), update its row here. Then run:

```bash
python3 scripts/build_catalog.py
```

The change is propagated into:

- `registry/BUILD_STATUS.md` (live counts and links);
- `master/<category>/<subject>/<product-folder>/README.md` (front matter + Build tracker table);
- `master/<category>/<subject>/README.md` (item table);
- `master/<category>/README.md` (division table);
- `master/<category>/<subject>/entries.csv` and `data/passive-incomes-catalog.csv` (tracking columns).

## Operational views

- [Build queue](BUILD_QUEUE.md) and [full machine-readable queue](build-queue.csv): generated source-wave ordering and work routes for all open opportunities.
- [Live build status](BUILD_STATUS.md): actual stage counts and implementation links.
- [Existing-asset audit](asset-audit-queue.csv): candidate owners and verification tasks; not a completed asset inventory.
- [Architecture](../docs/architecture.md): identities, layers, dependencies and stage gates.

Only the build register is editable for stage and implementation status. Do not edit the generated queue or counts manually.

## Columns

| Column | Required | Example | Notes |
|---|---|---|---|
| `Item ID` | yes | `OP-036` | Do not change; matches the catalogue. |
| `Opportunity` | generated | `Music project health checker` | Regenerated from source on build. |
| `Division` | generated | `Creative technology` | Regenerated from source on build. |
| `Subject` | generated | `Creative audio` | Regenerated from source on build. |
| `Build status` | yes | `built` | See vocabulary below. |
| `Repository URL` | when built | `https://github.com/jayprophit/op-036-music-project-health-checker` | The repo that was built for this item. |
| `Artifact or app URL` | optional | `https://example.com/health-checker` | Live product, download or demo. |
| `Built by` | optional | `jayprophit` | GitHub handle or name. |
| `Built at` | optional | `2027-02-01` | ISO date preferred. |
| `Notes` | optional | `Read-only project report; tested on 20 projects; £20 licence` | Scope, evidence, limitations. |

## Build status vocabulary

| Status | Meaning |
|---|---|
| `idea` | Catalogue entry only — nothing built (default for new records) |
| `spec` | Scope, acceptance criteria and pricing defined |
| `building` | Implementation in progress |
| `prototype` | Working local artifact; preliminary tests passed, release gates outstanding |
| `beta` | Working build with test users / pilot |
| `built` | Implementation complete and passes its release gate |
| `released` | Commercially released; delivery and applicable release gates evidenced |
| `blocked` | Cannot proceed; put the reason in `Notes` |
| `archived` | Retired or superseded; kept for the record |

## How to submit a build

**Option A — pull request**

1. Edit only your item's row in `registry/built-products.csv`.
2. Run `python3 scripts/build_catalog.py` and commit the registry plus regenerated files.
3. Open a pull request describing what you built, how you validated it and any limitations.

**Option B — issue**

Open an issue using the **Register a built item** template with the item ID, repository URL and a short description.

## Rules

- Only add a repository URL for something that actually exists and that you built (or have permission to list).
- Be honest about status. `beta` and `built` are fine; `released` means commercial release and delivery are evidenced; merely publishing a prototype is not a release.
- Do not put credentials, customer data or private information in any field.
- Note relevant licence, rights and regulatory limits in `Notes`.

## Generated platform and stack planning view

[`platform-stack-matrix.csv`](platform-stack-matrix.csv) maps each registered ID to a delivery profile and evidence disposition. Update the profile or version-bound record, then regenerate via `python3 scripts/build_platform_stack_register.py`; do not hand-edit generated rows or use this view as a second build-status authority. The [delivery standard](../quality/platform-support/README.md) defines the evidence needed for completed builds.
