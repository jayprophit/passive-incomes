# Universal engineering architecture layer

Applied from **Universal Document-to-Architecture Engineering Protocol v1.0**.

| Register | Rows/purpose |
|---|---:|
| `source-registry.csv` | 88 sources with hashes/provenance |
| `building-blocks.csv` | 1516 deduplicated BLK records extracted from ingested data |
| `requirements.csv` | 1516 proposed requirements tied to building blocks |
| `architecture-map.csv` | 2237 building-block/layer mappings (40 layers) |
| `registry-index.csv` | 50 protocol registries mapped to existing/new locations |
| `product-opportunities.csv` | 882 catalogue opportunities classified into buildable deliverable types/formats |
| `work-packages.csv` | 710 open work packages including specifications |
| `knowledge-graph.jsonl` | 5269 relationship edges |
| `architecture-layers.csv` | 40 layers with mapped counts |

## Current coverage (separate metrics — never combined)
- Sources processed: **88/88** local discovered sources.
- Unique extracted building blocks: **1516** (proposals; unverified).
- Proposed requirements: **1516**.
- Product opportunities classified: **882/882**.
- Existing prototypes: **172/882**.
- Existing specs: **2**; unbuilt ideas: **708**; open work packages (including specs): **710**.
- Independent verification: **0/172** (no named independent verifier evidence).
- No new prototypes built by this mapping run.

Completed prototype work packages (not independent acceptance) retain their original IDs in [completed-work-packages.csv](completed-work-packages.csv).

## Limits and rules
- Extraction/mapping does not implement or verify a capability.
- Architecture layers were inferred by keyword heuristics and marked `KEYWORD_INFERENCE_UNVERIFIED` in `architecture-map.csv`.
- Deliverable format classification is a starting specification for work packages; each product needs product-specific scope/tests/acceptance.
- Source claims and legal/financial/scientific definitions remain unverified; see `verification/`.
- Do not claim released/commercial status from mapping or classification.
