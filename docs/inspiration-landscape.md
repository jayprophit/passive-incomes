# Inspiration landscape — open-source and proprietary sources

**Snapshot:** 2026-12-29. Structured data: `data/reference/inspiration-register/`.  
**Status:** product/architecture research only; no code, design, data or brand copying; no endorsement or affiliation; no legal/compliance advice.

## Why this review
After building OP-881 (impact funding/governance) and OP-882 (rewards/allocation/compliance), this review asks what mature open-source projects and proprietary platforms do well, what fits Passive Incomes' non-custodial/recordkeeping prototype boundaries, and what should **not** be copied or claimed.

## Open-source findings (52 repos)
| Area | Examples (star snapshot date in CSV) | What to study | Repo use |
|---|---|---|---|
| Financial research & portfolios | OpenBB, Maybe, Firefly III, Ghostfolio, Actual Budget, Portfolio Performance | modular data providers, local-first ledgers, import/export, dashboard hierarchy | OP-828/849/882, privacy-first UX, provenance |
| Trading automation | Freqtrade, Hummingbot, NautilusTrader, Lean, Backtrader, FinRL | backtesting/paper modes, strategy interfaces, risk controls | OP-833/879 paper-only — **no live trading** |
| Funding/grants/donations | Open Collective, Liberapay, Bountysource, Gitcoin, Submittable/Fluxx (proprietary) | transparent budgets, expenses, bounties, milestones | OP-836–838/881, non-custodial records |
| Governance/custody/contracts | Snapshot, Safe, OpenZeppelin | proposal/voting UX, approvals, timelocks, audited libraries | OP-841/875 — simulation/checklists only, no custody |
| Learning | Moodle, Open edX, Canvas LMS | course structure, progress, plugins, accessibility | templates for OP-843–845/869/874 |
| Commerce | WooCommerce, Medusa, Saleor, Spree, Vendure | extension/plugin boundaries, catalogs, multi-vendor | OP-842/846/870/880 templates |
| Social/community | Mastodon, Discourse, PeerTube, Ghost, WordPress | moderation, federation, roles, publishing | community/moderation policy templates |
| CRM/ERP/jobs | OpenCATS, EspoCRM, SuiteCRM, Odoo, ERPNext | metadata-driven entities, pipelines, permissions | OP-881/882 generic forms, no auto-hiring |
| AI efficiency/serving | Microsoft BitNet, facebookresearch/blt, vLLM, Ollama, llama.cpp | quantisation/local serving, benchmark reproducibility | OP-876/877 — claims checklist, no model claim |
| Analytics/BI | Superset, Metabase, Grafana, PostHog | dashboards, event capture, self-hosted privacy | OP-866/872/878 dashboard/claims templates |
| Policy/identity/secrets | Open Policy Agent, OpenSCAP, Keycloak, Authentik, Veramo, Vault | policy-as-code, SSO/MFA, secrets, verifiable credentials | hardening roadmap and OP-853 template |

## Proprietary findings (29 products)
- **Financial terminals/analytics:** Bloomberg Terminal, LSEG Workspace, FactSet, S&P Capital IQ, Morningstar Direct, BlackRock Aladdin. Study provenance, dense analyst workflows, watchlists, scenario analysis, controls and audit. Do not copy proprietary data/UI or imply affiliation; do not give investment advice.
- **Platform/CRM/workflow:** Salesforce, ServiceNow, Palantir Foundry. Study metadata-driven forms, lineage/ontology, permissions and audit. Avoid enterprise over-complexity and surveillance claims.
- **Commerce/creator/learning:** Shopify Plus, Elementor Pro, Udemy Business, Coursera for Business, Teachable, Kajabi, Patreon, Substack. Study onboarding, reusable templates, convenience tiers, analytics and ecosystem/plugin governance. Avoid pay-to-win, income promises and dark patterns.
- **Grants/charity:** Submittable, Fluxx, Blackbaud, Givebutter. Study proposal forms, review pipelines, milestones, donor privacy and transparent allocation. No custody/solicitation without counsel.
- **Personal finance:** YNAB, Monarch Money. Study onboarding, reconciliation, clear dashboards and shared planning; not advice.
- **Payments/compliance/trading/custody:** Stripe (API docs/idempotency/test modes), Binance (fee-share referral cautions), Chainalysis (risk/evidence workflows), Fireblocks/Coinbase Prime (custody controls). These reinforce boundaries: **no payments, custody, exchange keys or live trading in prototypes**.
- **Identity:** World Network / World ID illustrates proof-of-personhood appeal and serious biometric/privacy/exclusion concerns. Keep OP-853 as a design/threat model only.

## Top lessons for Passive Incomes
1. **Provenance and uncertainty first** — financial inspirations make source/date/status visible. Our records should retain source labels, evidence links and "not verified" status.
2. **Local-first, exportable, testable** — the strongest open-source personal-finance projects are self-hosted/portable. OP-881/882 already use SQLite + JSON export/restore and stdlib-only APIs; continue testing state transitions.
3. **Modularity over monoliths** — mature platforms expose plugins/extensions. Our next build step should be explicit adapters/importers and schema versions, not a giant rewrite.
4. **Trust is controls + audit, not tokens** — grants, custody and compliance products show approvals, conflicts, audit trails and segregation of duties. Our non-custodial boundary is a feature, not a gap to hide.
5. **UX clarity beats feature count** — dashboards, forms, empty states and docs matter; add accessibility and browser qualification next.
6. **No pay-to-win / no dark patterns** — creator and learning platforms show convenience tiers; our policy templates keep reward rates and governance equal across tiers.
7. **AI efficiency claims need evidence** — BitNet/BLT/local-serving repos are research/code starting points; OP-876/877 stay checklists until benchmarks and hardware are replicated.
8. **Licence hygiene** — many attractive repos are AGPL/GPL/custom/NOASSERTION. Independent patterns and clean-room implementation; never copy code or assets without checking obligations.

## Recommended next build priorities
1. **Browser/accessibility qualification** for OP-881/882 across Chromium, Firefox and WebKit + mobile viewport.
2. **Schema/versioned import adapter templates** (CSV/JSON imports with dry-run validation and provenance fields).
3. **Audit event log** for create/update/delete/export/restore in OP-881/882 (append-only events).
4. **Charts and evidence export** for lifetime/treasury scenarios and contribution/allocation summaries.
5. **Production architecture blueprint** building on Keycloak/Vault/OPA/Superset inspirations (SSO, secrets, policy, dashboards) without adding runtime dependencies to prototypes.
6. **Revalidated licence matrix** before using any open-source code; currently the register is design research only.

## Boundaries
No source code, proprietary interface, dataset, course, brand or design was copied. The register includes no verified claim that a product has a feature beyond general public positioning; verify official sources before decisions. No compliance, security, financial or legal certification is implied.
