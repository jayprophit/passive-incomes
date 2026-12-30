# Repository reorganisation — 2026-12-29

The repository remains an append-only product catalogue and evidence library, now with a runnable platform layer, reusable templates and requirement traceability. Existing paths are preserved to avoid breaking links; new material is organised as follows.

## Canonical layout

| Area | Path | Purpose |
|---|---|---|
| Public entry | `PLATFORM.md`, `README.md` | Orientation, boundaries and links |
| Catalogue | `master/`, `data/passive-incomes-catalog.csv` | One permanent OP ID per opportunity and generated item pages |
| Source/extension data | `data/source/`, `data/extensions/` | Immutable 921-row source plus append-only added opportunities |
| Reference knowledge | `data/reference/` | Structured extracts from DeepSeek/ChatGPT sources; not automatically verified |
| Built products | `products/<OP-ID>/` | Artifacts, source, package README and evidence links |
| Full-stack platforms | `products/OP-881/`, `products/OP-882/` | Runnable local-first PWA + Python API + SQLite prototypes |
| Templates | `templates/` | Governance, reward, compliance, AI, engineering, product and domain templates |
| Registers | `registry/` | Built products, queues, coverage, quality, traceability, requirements |
| Engineering knowledge | `engineering-knowledge/` | Universal protocol sources, building blocks, requirements, work packages |
| Verification/evidence | `products/evidence/`, `quality/`, `verification/` | Manifests, structural checks and limited qualification evidence |
| Legal/commercial | `legal/`, `commerce/` | Draft templates and commercial planning; not advice |
| Integrations | `integrations/` | Export packs and maps for other owned repos (Genesis etc.) |

## What was added in this reorganisation
1. **Two full-stack builds** covering the new DeepSeek requirements: `OP-881` Impact Funding and Governance Platform and `OP-882` Rewards, Allocation and Compliance Console.
2. **Reusable template library** under `templates/` (governance, rewards, compliance, AI, engineering, product and domain templates).
3. **Traceability register** `registry/deepseek-requirements-traceability.csv` mapping every new opportunity `OP-836`–`OP-882` to an app module, workbook, register, template or research-only entry.
4. **Reference index** `data/reference/README.md` for the three DeepSeek design extracts.
5. **Build/CI validation** for the two apps and repository integrity.
6. **Validated import/audit hardening** — preview/commit JSON/CSV import endpoints, append-only audit log, browser qualification (12/12) and production architecture blueprint.

## Honest status
- All opportunity records remain **prototypes, ideas, templates or research registers — zero commercial releases**.
- `OP-881` and `OP-882` have local DB/production-baseline tests passing; browser/HTTP-route automation, accessibility, independent security test, legal review and customer validation remain outstanding.
- Domain templates are scaffolds, not implementations of supply-chain AI, CAD, quantum education, identity or live manufacturing.
- No custody, payments, tokens, payouts, exchange integration, live trading or identity collection is implemented.
