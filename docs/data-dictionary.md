# Data dictionary

This page explains every file, column, YAML field and status value in the repository.

## Files

| File | Rows | Description |
|---|---:|---|
| `data/source/Commercial_Portfolio_All_Entries.csv` | 921 | Original source register, unmodified. Includes opportunities, taxonomy/context rows and aliases. |
| `data/passive-incomes-catalog.csv` | 742 | Clean catalogue: the 742 `Opportunity / component` rows plus six build-tracking columns and a `Product folder` path column. |
| `data/divisions.csv` | 14 | Category index: order, name, slug, scope, counts, waves. |
| `data/subjects.csv` | 17 | Subject index: name, slug, count, division breakdown. |
| `master/<category>/<subject>/entries.csv` | subset | Same columns as `data/passive-incomes-catalog.csv`, filtered to one division + subject. |
| `registry/built-products.csv` | 742 | The editable build register (one row per item). Source of truth for build tracking. |
| `master/<category>/<subject>/<product-folder>/README.md` | 1 per product | Product folder with a human + machine record for one opportunity. |
| `docs/market-evidence.md` | 16 | Sector indicators with source links and limitations. |
| `docs/revenue-models.md` | 21 | Revenue models reference register. |
| `docs/repository-lineage.md` | 33 | Repository/business lineage records. |

## Source columns (35)

| Column | Meaning |
|---|---|
| `Order` | Row order in the original register (1–921). |
| `Entry / product / service` | Name of the opportunity, component or reference record. |
| `Record type` | `Opportunity / component`, `Field / format`, `Repository / business`, `Revenue method`, `Process stage`, `Additional mention / alias`, `Asset class` or `Division`. Only `Opportunity / component` rows become catalogue items. |
| `Opportunity ID or reference` | `OP-001`–`OP-742` for opportunities; a reference label or opportunity ID for other record types. |
| `Price low (£)` | Proposed minimum selling price in GBP; blank where not priced. |
| `Price high (£)` | Proposed maximum selling price in GBP; blank where not priced. |
| `Billing unit / model` | What the price is per (e.g. `per licence`, `per month`, `per project`, `per copy`). |
| `Development estimate` | Planning estimate of development time. |
| `Launch estimate` | Planning estimate of time to launch (sometimes `Qualification dependent`). |
| `Adoption scenario after launch` | Planning estimate of time from launch to broader adoption. |
| `Launch phase` | Delivery wave: `W1 Digital products`, `W2 Paid services`, `W3 Standalone software`, `W4 Scalable platforms`, `W5 Major ecosystems`. |
| `Division / field` | Category (commercial division) — 14 values for opportunity rows. |
| `Origin / canonical owner` | The project, asset or experience that owns or originates the item. |
| `Commercial status` | From the source: `Not started`, `Audit required`, or other lineage status. Not edited by this repository. |
| `Readiness / evidence` | What readiness evidence exists (e.g. existing asset reported; qualification needed). |
| `Target customers` | Intended customer groups. |
| `Market segment` | Subject — 17 values. |
| `Market opportunity / scope` | The market thesis / scope statement. |
| `Pros / advantages` | Commercial and technical strengths. |
| `Cons / risks` | Risks, limitations and barriers. |
| `Competitive alternatives` | Existing alternatives and competitors. |
| `Market cap` | `N/A — no listed equity` on all items (unlisted concepts; no market cap is asserted). |
| `Product-specific market size` | `Not researched; see sizing inputs` unless populated. |
| `Scenario TAM (£/yr)` | Blank — no assumptions yet. |
| `Scenario SAM (£/yr)` | Blank — no assumptions yet. |
| `Scenario SOM (£/yr)` | Blank — no assumptions yet. |
| `Market sizing input status` | `Missing assumptions` for all 742 opportunity rows. |
| `Sector evidence IDs` | Semicolon-separated `MKT-xx` references to `docs/market-evidence.md`. |
| `First revenue route` | The expected first way money arrives (e.g. paid pilot, first purchase at launch). |
| `Market validation action` | The validation step to do before or alongside building. |
| `Next action` | The immediate next step recorded in the source. |
| `Release gate / requirements` | The bar that must be met before release. |
| `Source entry ID` | Stable source row reference, e.g. `SRC-0001`. |
| `Original discussion / provenance` | The discussion or catalogue the row came from. |
| `Trace resolution` | `Preserved original row`, `New granular opportunity`, `Taxonomy or strategy; not a separate SKU` or `Existing opportunity or alias`. |

## Added columns (7)

The six build-tracking columns are **not** part of the source data. They come from `registry/built-products.csv` and are merged into `data/passive-incomes-catalog.csv`, subject `entries.csv` files and product YAML front matter. `Product folder` is generated from the division, subject and product name.

| Column | Meaning |
|---|---|
| `Build status` | `idea` (default), `spec`, `building`, `prototype`, `beta`, `built`, `released`, `blocked` or `archived`. |
| `Repository built` | URL of the repository implementing the item. Blank until built. |
| `Artifact or app URL` | URL of the live product, download or demo. Optional. |
| `Built by` | GitHub handle or name of the builder. |
| `Built at` | Build/release date (ISO `YYYY-MM-DD`), or a free-text date. |
| `Build notes` | Scope, limitations, validation outcome, links to evidence. |
| `Product folder` | Repo-relative path to the product's record, e.g. `master/digital-products/construction-and-infrastructure/op-001-timesheet-and-pay-tracker/README.md`. |

### Registry column mapping

`registry/built-products.csv` uses these headers:

| Registry header | Catalogue column | YAML key |
|---|---|---|
| `Item ID` | `Opportunity ID or reference` | `id` |
| `Opportunity` | `Entry / product / service` | `title` |
| `Division` | `Division / field` | `division` |
| `Subject` | `Market segment` | `subject` |
| `Build status` | `Build status` | `build_status` |
| `Repository URL` | `Repository built` | `repository_built` |
| `Artifact or app URL` | `Artifact or app URL` | `artifact_url` |
| `Built by` | `Built by` | `built_by` |
| `Built at` | `Built at` | `built_at` |
| `Notes` | `Build notes` | `build_notes` |

## Product YAML front matter

Each `master/<category>/<subject>/<product-folder>/README.md` starts with a YAML block:

| Key | Type | Description |
|---|---|---|
| `id` | string | `OP-xxx` |
| `title` | string | Opportunity name |
| `record_type` | string | Always `Opportunity / component` |
| `division` / `division_slug` | string | Category name and folder slug |
| `subject` / `subject_slug` | string | Subject name and folder slug |
| `price_low`, `price_high` | number or null | GBP price bounds |
| `currency` | string | `GBP` |
| `billing_model` | string or null | Billing unit |
| `launch_phase` | string or null | e.g. `W3 Standalone software` |
| `launch_wave` | string or null | `W1`–`W5` |
| `development_estimate`, `launch_estimate`, `adoption_after_launch` | string or null | Planning estimates from the source |
| `origin` | string or null | `Origin / canonical owner` |
| `commercial_status` | string or null | Source status |
| `readiness_evidence` | string or null | Source readiness field |
| `target_customers` | string or null | Target customers |
| `market_segment` | string or null | Same as `subject` |
| `first_revenue_route` | string or null | First revenue route |
| `market_sizing_status` | string or null | `Missing assumptions` |
| `sector_evidence_ids` | list | e.g. `["MKT-02", "MKT-04"]` |
| `source_entry_id` | string or null | `SRC-xxxx` |
| `provenance` | string or null | Original discussion / provenance |
| `trace_resolution` | string or null | Trace resolution |
| `product_folder` | string | Repo-relative product folder, e.g. `master/digital-products/construction-and-infrastructure/op-001-timesheet-and-pay-tracker/` |
| `build_status` | string | Build status (default `idea`) |
| `repository_built` | string or null | Repository URL |
| `artifact_url` | string or null | Artifact/app URL |
| `built_by`, `built_at`, `build_notes` | string or null | Build metadata |

## Status vocabulary

| Value | Meaning |
|---|---|
| `idea` | Catalogue entry only; nothing built (default for new records) |
| `spec` | Scope, acceptance criteria and pricing defined |
| `building` | Implementation in progress |
| `prototype` | Working local artifact; preliminary tests passed, release gates outstanding |
| `beta` | Working build with test users / pilot |
| `built` | Implementation complete and passes its release gate |
| `released` | Commercially released; delivery and applicable release gates evidenced |
| `blocked` | Cannot proceed; reason in notes |
| `archived` | Retired or superseded; kept for the record |

## Index field glossary

- **Category** = commercial division (the `Division / field` field). 14 values.
- **Subject** = market segment (the `Market segment` field). 17 values.
- **Wave** = launch phase `W1`…`W5` (the first token of `Launch phase`).
- **Product** = one `Opportunity / component` row, identified by `OP-xxx`, stored in its own product folder `master/<category>/<subject>/<product-folder>/`.
- **Record** = any row in the 921-row source register (item, taxonomy, alias, etc.).

