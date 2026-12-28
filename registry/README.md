# Build registry

`built-products.csv` is where the catalogue becomes a living index.

Every one of the 742 products has one row here, starting at `Build status = idea` with empty build fields. When a product is built (or scoped, tested, released, blocked or archived), update its row here. Then run:

```bash
python3 scripts/build_catalog.py
```

The change is propagated into:

- `master/<category>/<subject>/<product-folder>/README.md` (front matter + Build tracker table);
- `master/<category>/<subject>/README.md` (item table);
- `master/<category>/README.md` (division table);
- `master/<category>/<subject>/entries.csv` and `data/passive-incomes-catalog.csv` (tracking columns).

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
| `idea` | Catalogue entry only — nothing built (default for all 742) |
| `spec` | Scope, acceptance criteria and pricing defined |
| `building` | Implementation in progress |
| `beta` | Working build with test users / pilot |
| `built` | Implementation complete and passes its release gate |
| `released` | Publicly available / on sale |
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
- Be honest about status. `beta` and `built` are fine; `released` means it is actually available.
- Do not put credentials, customer data or private information in any field.
- Note relevant licence, rights and regulatory limits in `Notes`.
