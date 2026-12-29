# Genesis Financial Intelligence — Passive Incomes integration pack

This folder maps reusable Passive Incomes assets to the **Genesis Financial Intelligence System** requirements captured in Genesis `docs/GENESIS_FINANCIAL_INTELLIGENCE_HANDOFF.md` and this ChatGPT project conversation.

## Files
- `requirement-asset-map.csv` — 14 requirement areas: existing Genesis state, reusable Passive Incomes assets, what to reuse, what Genesis must build new, priority and cautions.
- `finance-opportunities.csv` — 230 finance/investment/trading/property/wealth-related opportunities from the Passive Incomes catalogue with build status and artifact links.
- `manifest.json` — machine-readable summary, hashes and boundaries.

## What is actually implemented in Passive Incomes
Prototype workbooks/apps/templates exist, including OP-828 crypto/fiat portfolio ledger, OP-829 DeFi compounding calculator, OP-830 staking tracker, OP-833 paper trading log, OP-835 CeFi/DeFi risk comparison and the OP-743–OP-766 investment/property/asset workbook suite.

## What is NOT implemented
No live exchange/broker integration, production PostgreSQL/event-driven ledger, deterministic risk engine, market-data pipeline, self-learning model registry/feature store, DeFi wallet adapters or commercial multi-tenant platform exists. Treat Passive Incomes as schema/UX/checklist/test-idea input and build Genesis-native production services with audit-first stages.

## Mandatory boundaries
- AI → strategy proposal → deterministic risk engine → policy → execution engine → adapter.
- Research → Paper → Live; Live disabled by default; explicit approvals and kill switch.
- No API keys/seeds/passwords in repo; trading-only keys without withdrawal permission; secrets manager.
- Not financial, legal or tax advice; no guaranteed returns; revalidate all provider/rate/regulatory information.
