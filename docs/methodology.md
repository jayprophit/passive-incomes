# Methodology and provenance

## 1. Purpose

This repository exists to make a large commercial brainstorm usable: navigable by category and subject, honest about readiness, and linked to the repositories that get built from it.

## 2. Sources ingested

| Source | What it contributed |
|---|---|
| ChatGPT conversation **“Monetising Existing Ideas”** | The visible chat feed: the initial 88-opportunity catalogue, the expansion areas (digital products, construction, science, sustainability, physical products, electronics, creative industries, cybersecurity, education, industry verticals, financial technology, marketplaces, revenue methods, asset classes), the delivery waves and the recommended first ten. |
| `Commercial_Portfolio_Master.xlsx` (attached, v1) | 11 worksheets: ALL ENTRIES, Overview, Opportunity register, Divisions, Repository lineage, Revenue models, Execution roadmap, Market analysis, Market sizing, Market evidence, Feed trace, START.HERE. Source of the overview, first-ten table, market evidence IDs, revenue-model register and division scopes. |
| `Commercial_Portfolio_All_Entries.csv` (attached) | 921 rows × 35 columns. Preserved unmodified at [`data/source/Commercial_Portfolio_All_Entries.csv`](../data/source/Commercial_Portfolio_All_Entries.csv). This is the machine source for the catalogue. |

The chat feed and the workbook tell the same story at different resolutions; the CSV is the row-level record that both were built from. Where there was a difference in presentation (for example, the workbook Overview counts by launch phase, the CSV carries `Launch phase` per row), the CSV was treated as the system of record.

## 3. Reconciliation of the 921 source rows

| Record type | Rows | Treatment in this repository |
|---|---:|---|
| Opportunity / component | 742 | Became catalogue items `OP-001`–`OP-742`. One Markdown record each. |
| Field / format | 41 | Taxonomy; not separate items. Listed in the source register only. |
| Repository / business | 33 | Summarised in [`docs/repository-lineage.md`](repository-lineage.md). |
| Revenue method | 30 | Summarised in [`docs/revenue-models.md`](revenue-models.md). |
| Process stage | 24 | Execution roadmap stages; left in the source register. |
| Additional mention / alias | 20 | Resolved to an existing opportunity ID; not duplicated as new items. |
| Asset class | 17 | Portfolio asset inventory; left in the source register. |
| Division | 14 | Full 14-row scopes used for category READMEs. |
| **Total** | **921** | |

### Opportunity-level trace resolution

Of the 742 items: 567 are new granular opportunities from detailed feed ingestion; 175 are preserved original rows (88 original + 87 expanded). No opportunity row was dropped, renamed or merged.

### Checks performed

- 742 opportunity rows found; IDs contiguous `OP-001`–`OP-742`; no duplicates.
- Every opportunity has a non-empty division and market segment.
- Every opportunity has a non-empty price unit/billing model, first revenue route, market thesis, pros, cons, competitive alternatives, validation action, next action and release gate.
- Sum of wave counts = 184 + 14 + 287 + 177 + 80 = 742.
- Sum of category counts = 62 + 65 + 11 + 70 + 74 + 29 + 76 + 41 + 161 + 37 + 3 + 66 + 45 + 2 = 742.
- Sum of subject counts = 113 + 74 + 73 + 68 + 67 + 65 + 60 + 45 + 38 + 37 + 32 + 24 + 14 + 12 + 11 + 6 + 3 = 742.
- Price bounds: 587 priced items; price low range £3–£2,500; median low £5 and median high £100.
- Market cap is `N/A — no listed equity` on all 742; TAM/SAM/SOM are blank on all 742; market sizing status is `Missing assumptions` on all 742.

## 4. Taxonomy decisions

**Folder hierarchy.** One `master/` folder at the repository root contains: category folders (division slug), subject folders (market-segment slug) inside each category, and one product folder (`<op-id>-<product-slug>`) inside each subject. This mirrors the source spreadsheet: division → market segment → product.

**Category = `Division / field`.** The 14 divisions and their order come from the Division rows (Order 875–888) in the master portfolio and the source conversation. Folder slugs are lower-case, ASCII and hyphenated (e.g. `business-technology`).

**Subject = `Market segment`.** There are 17 non-empty segments. Subjects were kept exactly as recorded in the source; within a category they are ordered by item count (descending) then alphabetically; across the catalogue they are ordered by count.

**Item ID = `Opportunity ID or reference`.** IDs are stable and never reused. Aliases keep the ID of the opportunity they mention.

**Slugs.** Slugs are derived mechanically from the display names. The display names remain the source of truth in all tables and YAML fields.

No source wording was rewritten. Long text fields are reproduced verbatim from the 742 opportunity rows. The only authored text is this repository's framing (README, report, guides, generated summaries).

## 5. Generated outputs

[`scripts/build_catalog.py`](../scripts/build_catalog.py) reads the source CSV and the build register and writes:

- `master/README.md` — master index of all categories/subjects (category → subject → product);
- `master/<category>/README.md` — category summary, subject list, every product in the division;
- `master/<category>/<subject>/README.md` — subject summary and product table;
- `master/<category>/<subject>/entries.csv` — full tabular rows for the subject plus build-tracking columns and product folder paths;
- `master/<category>/<subject>/<product-folder>/README.md` — one folder per product, each holding its full record with YAML front matter and a citation block;
- `data/passive-incomes-catalog.csv` — all 742 products with build-tracking columns and `Product folder` paths;
- `data/divisions.csv`, `data/subjects.csv` — indexes with counts;
- `registry/built-products.csv` — created with one row per opportunity if absent; existing values are preserved on re-run.
- `registry/BUILD_STATUS.md` — live build counts and artifact/implementation links.

The public product library lives under `products/<OP-ID>/` and is not generated by `build_catalog.py`; regeneration preserves all files there. Batch 001 and Batch 002 artifacts and validation evidence are listed in the corresponding manifests under `products/evidence/`. Existing-asset audit candidates are tracked in `registry/asset-audit-queue.csv`.

The script uses only the Python standard library (3.9+). It now updates only generated files, preserves other files and legacy directories, and fails closed on ID removal, duplicates or path migrations. Store new artifacts in `products/<OP-ID>/`; change tracking in `registry/built-products.csv`. The original source is preserved for this build batch; future source additions must use unique permanent IDs and preserve provenance. Run `python3 -m unittest discover -s tests -v` before regeneration changes are published.

## 6. What is authored vs what is source

- **Source:** every field in the 742 opportunity rows, the division scopes, the 16 market evidence rows, the 21 revenue models, the repository lineage records, the first-ten ordering.
- **Authored for this repository:** the README, the public report, the build guide, the methodology and data dictionary, folder structure, summaries, and the build-tracking design.
- **Not asserted:** commercial readiness, revenue forecasts, market capitalisation, product-level TAM/SAM/SOM, legal title, or the existence of repository URLs. Market-size figures are absent because assumptions are absent.

## 7. Known limitations

1. **The catalogue is a planning artefact.** Prices, development times, launch times and adoption horizons are estimates, not quotes or predictions.
2. **The 742 are not 742 independent products.** Components, variants and overlapping applications are included. Bundle related IDs into one build where that makes commercial sense.
3. **Sector indicators are broad context.** They come from different populations and periods, overlap, and must not be summed or treated as TAM; see [`docs/market-evidence.md`](market-evidence.md).
4. **Some fields are blank by design.** 155 items have no price; TAM/SAM/SOM are blank for all items.
5. **Provenance labels are labels.** `Original 88-opportunity catalogue`, `Expanded commercial catalogue` and `Detailed feed ingestion` trace where rows came from, but do not constitute a legal rights audit.
6. **Source evidence is dated 28 December 2026.** Verify links and updated figures before relying on them.
7. **The chat feed is not reproduced in full.** This repository is a structured synthesis; the source conversation and the original workbook are the primary documents.

## 8. Maintenance

1. Fill in a build field for an item in `registry/built-products.csv`.
2. Run `python3 scripts/build_catalog.py`.
3. Commit the registry change and the regenerated files.
4. For new opportunities, append a same-schema file under data/extensions/ using unique permanent IDs, Order and Source entry ID. Preserve the original source snapshot. Corrections to existing entries require an explicit provenance-preserving migration. Never edit generated files directly for data changes.

## 9. Provenance statement and licence

The public report and catalogue were assembled on 28 December 2026 from the user's own ChatGPT conversation “Monetising Existing Ideas” and attached exports. Published under the MIT Licence; see [`LICENSE`](../LICENSE). No warranty is given.

