# Portfolio reconciliation — 2026-12-30

**Scope:** conservative, machine-generated reconciliation of all **882 registered opportunities** against the catalogue, build registry, local artifacts and evidence manifests. This is not an independent audit, market validation or revenue verification.

## Results
- Registered opportunities: **882**
- Immutable source rows preserved: **921**
- Local artifacts present and manifest-matched: **184**
- Build status: **184 prototype**, **2 spec**, **696 idea**, **0 commercial releases**
- Browser-qualified products: **2** (OP-881, OP-882) — the 12 browser/viewport combinations cover those two products only
- Independently qualified products evidenced: **0**
- Commercially packaged products evidenced: **0**
- Listed/distributed products evidenced: **0**
- Actual revenue evidenced: **£0**
- Exact title duplicate groups: **0**
- Portfolio-wide lifecycle records: `registry/opportunity-lifecycle.csv` (882 rows)
- Machine summary: `registry/portfolio-reconciliation-summary.json`

## Lifecycle distribution (conservative)
| Stage | Count | Meaning |
|---|---:|---|
| 1 — Opportunity discovered | 696 | Idea/opportunity record only; no built artifact evidenced |
| 3 — Requirements registered | 2 | Specification only; no implementation evidenced |
| 5 — Product built (prototype) | 184 | Prototype artifact present and manifest-matched; independent qualification, packaging, distribution and revenue not evidenced |

No opportunity is recorded as independently qualified, commercially packaged, distributed or revenue-generating. Stages 6–14 are not claimed without evidence.

## Product-family distribution
Generated in `registry/portfolio-reconciliation-summary.json` (17 populated family labels plus review/unclassified). Family inference is keyword/format-based and **must be reviewed**; e.g. 68 opportunities remain `Unclassified / review`, and many share overlapping family traits.

## Notable gaps/risks
- Prototype link ratio (184/882 = 20.86%) is **not** a product completion percentage.
- Some opportunities represent services, income methods or investment categories rather than buildable software.
- Market sizing, prices, adoption horizons and demand claims remain hypotheses/missing data; no live revenue exists.
- Most prototypes have package test evidence in manifests/batch tests but no independent acceptance, accessibility certification, production security review or commercial packaging.
- No duplicate exact titles were found; near-duplicate and overlapping-scope review remains manual.
- No market sizes, sales, revenue or customers were invented.

## Re-run
`python3 scripts/build_factory_audit.py`
