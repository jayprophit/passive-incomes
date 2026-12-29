# Data

This folder holds the machine-readable backbone of Passive Incomes.

| File | Rows | What it is |
|---|---:|---|
| [`source/Commercial_Portfolio_All_Entries.csv`](source/Commercial_Portfolio_All_Entries.csv) | 921 | The original attached register, unmodified, exactly as supplied in `Commercial_Portfolio_All_Entries.csv` (UTF-8 with BOM, 35 columns). |
| [`passive-incomes-catalog.csv`](passive-incomes-catalog.csv) | 742 | The cleaned catalogue: the 742 `Opportunity / component` rows, preserved in source order, plus six build-tracking columns merged from `registry/built-products.csv` and a `Product folder` path column. |
| [`divisions.csv`](divisions.csv) | 14 | Category (division) index: order, name, slug, scope, opportunity count, subjects, wave counts. |
| [`subjects.csv`](subjects.csv) | 17 | Subject (market segment) index: name, slug, opportunity count, division breakdown. |

## Source integrity and extension

The imported snapshot is locked by [source.lock.json](source/source.lock.json). New opportunities use [extensions/](extensions/README.md); do not overwrite the original 921-row file. Regenerate and validate with `python3 scripts/build_catalog.py` and `python3 scripts/verify_portfolio.py`.

## Source vs cleaned

The 921 source rows break down as:

- **742** `Opportunity / component` → these become `OP-001`–`OP-742` and populate `master/`.
- **179** other rows (14 divisions, 41 field/formats, 33 repositories/businesses, 30 revenue methods, 24 process stages, 17 asset classes, 20 aliases) → kept in the source file; context is presented in `docs/` and in the category READMEs.

Nothing in the source file has been deleted or rewritten. The cleaned catalogue keeps every one of the 35 original columns and adds: `Build status`, `Repository built`, `Artifact or app URL`, `Built by`, `Built at`, `Build notes`, `Product folder`.

## Regenerating

```bash
python3 scripts/build_catalog.py
```

This rewrites `passive-incomes-catalog.csv`, `divisions.csv`, `subjects.csv` and the generated files in `master/` from the source CSV and registry, without deleting other files or asset directories. It updates `registry/BUILD_STATUS.md` as well.

Column definitions, YAML front-matter fields and status values are documented in [`docs/data-dictionary.md`](../docs/data-dictionary.md).

## Quick facts

- Price data present for 587 of 742 items (79.1%); 155 blank.
- Price low range £3–£2,500; median low £5; median high £100.
- Market cap: `N/A — no listed equity` on all 742.
- TAM/SAM/SOM: blank on all 742; `Market sizing input status`: `Missing assumptions` on all 742.
- Commercial status: 718 `Not started`, 24 `Audit required`; 0 launched.
- Waves: W1 184 · W2 14 · W3 287 · W4 177 · W5 80.
- Licence: MIT (see [`LICENSE`](../LICENSE)).

