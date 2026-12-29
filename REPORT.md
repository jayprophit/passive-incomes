# Passive Incomes — Public Report

**Public report on a portfolio of 835 income-generating opportunities, organised by category and subject so each one can be built, stored digitally, or cited to the repository built for it.**

| | |
|---|---|
| **Author** | Jonathan Powell ([@jayprophit](https://github.com/jayprophit)) |
| **Version** | 3.1.0 |
| **Date** | 29 December 2026 |
| **Repository** | <https://github.com/jayprophit/passive-incomes> |
| **Licence** | [MIT](LICENSE) |
| **Catalogue** | [`master/`](master/README.md) · 835 items · 14 categories · 19 subjects |
| **Data** | [`data/passive-incomes-catalog.csv`](data/passive-incomes-catalog.csv) · [`data/build-coverage-by-category.csv`](data/build-coverage-by-category.csv) |
| **Build yield** | **138 / 835 prototypes (16.53%) · 2 specs · 695 ideas · 0 commercially released** |
| **Cross-platform** | [`docs/platform-compatibility.md`](docs/platform-compatibility.md) · [`docs/fullstack-architecture.md`](docs/fullstack-architecture.md) · [`design-library/`](design-library/README.md) |

---

## Operational system

Current work is tracked in the [live build status](registry/BUILD_STATUS.md), [development queue](registry/BUILD_QUEUE.md) and [public product library](products/README.md). The [system architecture](docs/architecture.md) defines ownership, source integrity, artifact evidence, repository citations and release stages. The current register includes 835 opportunities (742 original plus 93 append-only additions) and **138 prototypes** across Batches 001–011 (8 in Batch 007, 20 in Batch 008, 12 in Batch 009, 8 in Batch 010 and 8 gap-closure prototypes in Batch 011), with two existing canonical assets linked at specification stage. Batch 003 contains 19 locally checked packages; Batch 004 adds 22; Batch 005 adds the remaining 31 asset-administration and online-business packages, completing prototype coverage of the first 53 append-only opportunities; Batch 008 adds OP-796–OP-815 (contracts, full-stack apps, creative/audio/video assets and blueprints), bringing appended coverage to all 93 appended opportunities. Eight candidate offers have a local preview and simulated delivery test. See the [commercial coverage index](docs/asset-and-online-business-coverage.md). Batch 006 added a bounded quality audit of all 82 then-current artifacts, product-specific first-use guides, 835 quality records and ten versioned licensed spreadsheet delivery editions. Original artifact bytes and commercial build stages are unchanged. The source analysis below remains the original portfolio baseline, not actual sales evidence.

## v3.1.0 — native evidence, 3D interchange samples and baseline security checks

- **Stable LibreOffice 26.2.7.3 native run:** 10/10 licensed editions, 8/8 workbooks, 16 scenarios, **140/140 cell checks, 0 formula errors**. Evidence: `quality/dispositions/spreadsheet-native/stable-libreoffice-rehearsal.json`. Microsoft Excel/iPad and GUI/device checks remain open.
- **3D format samples:** OP-100 adds GLB/GLTF/OBJ unit cube; OP-251 adds 3MF unit cube; local structural checks 4/4 PASS (`quality/format-samples-validation.json`). Not engine-, slicer- or manufacturing-tested.
- **Security baseline:** `quality/security-self-check.json` — 0 secret-pattern findings; 7/7 hardened apps retain auth/header/rate-limit/startup controls (not an external audit).
- **Review briefs:** `legal/counsel-review-brief.md` and `quality/security-review-brief.md` for qualified external reviews.
- **Counts unchanged:** 835 opportunities, 138 prototypes, 2 specs, 695 ideas, 0 commercial releases.

## v3.0.0 — production hardening, gap closure, verification, legal/governance and commercial infrastructure

**Current yield:** 138 prototypes / 835 opportunities (16.53%), 2 specs, 695 ideas, 0 commercial releases. **All 14 categories and 19 subjects now have at least one prototype**; all 93 appended opportunities remain covered. Original 742 baseline has 45 prototypes (6.06%).

- **Production hardening (7 apps):** OP-043, OP-045, OP-803, OP-804, OP-816, OP-819 and OP-828 include optional Basic/Bearer auth, security headers/CSP, per-IP rate limiting, TLS option, fail-closed startup validation, validated JSON restore CLI and production tests. Local-first defaults remain safe; no external pen test/audit/MFA/RBAC/backup scheduler claimed. See [`docs/production-hardening.md`](docs/production-hardening.md).
- **Catalogue gap closure — Batch 011 (8 existing opportunities):** OP-054, OP-124 (Sustainability), OP-034, OP-055 (Scientific intelligence), OP-048, OP-136 (Infrastructure), OP-085, OP-088 (Research and development). Original education/template/calculator/contract packs; scientific, engineering, safety, financial, legal and customer review outstanding. Manifest: `products/evidence/batch-011-manifest.json`.
- **Verification and live data:** `verification/` contains claims register, source register, 98 creator-platform rows and 23 blockchain-model rows all marked **pending primary-source/legal review**, plus offline structural checker. No platform terms or returns are claimed verified.
- **Legal, rights, privacy, compliance, laws, regulations, governance, consensus:** `legal/` provides policy templates, data/IP registers, compliance register, UK/EU/US starting checklists, charter, consensus/decision model, conflict-of-interest, AI/data governance and incident response. **Not legal advice.**
- **Commercial infrastructure:** `commerce/` provides productised business hypotheses (`business-products.csv`), offer ladder, readiness checklist, pricing/margin calculator, licence-key tool, refund/support/SLA templates, launch plan, fee verification, privacy-friendly analytics and tax/reconciliation templates. No real checkout, merchant account, hosted storefront or sales evidence exists yet.
- **Product-quality reviews:** `quality/hardening-review.md`, `quality/batch-011-gap-review.json` and production/accessibility/content checklists. Structural checks are not independent verification.
- **Protocol build modes:** required-file validation strengthened; **138 prototypes × 4 modes = 552 PASS**; `docs/protocol-security-review.md` records outstanding runtime, wallet/relay, audit and legal gates.

## Batch 010 — blockchain, crypto, fiat, NFT, DeFi, staking, mining and paper trading

The spreadsheet was extended append-only with **8 new opportunities OP-828–OP-835** in `data/extensions/2026-12-29-blockchain-fiat-trading.csv`, and every one was built as a prototype:

- **OP-828 Crypto and fiat portfolio ledger** — full-stack cross-platform PWA recordkeeping app (assets, transactions, manual prices, summary/export, launchers, optional Docker blueprint, 2 passing DB tests). Not financial/tax advice; no live prices, exchange or custody integration.
- **OP-829 DeFi compounding and yield scenario calculator** — offline HTML/CSV simulation with assumptions and risk notes; not a forecast.
- **OP-830 Staking reward tracker and validator checklist** — manual recordkeeping CSV and due-diligence checklist; no yield promise.
- **OP-831 NFT collection launch, provenance and rights pack** — metadata schema, mint planner and rights/launch checklists; no artwork included; not legal advice.
- **OP-832 Mining profitability and energy cost calculator** — offline scenario calculator and cost model; no profit guarantee.
- **OP-833 AI trading and scalping paper-backtest log** — paper-only journal, risk rules and backtest checklist; no signals, live advice or execution.
- **OP-834 Blockchain and smart-contract audit checklist pack** — audit checklist, evidence schema and threat-model worksheet; not an audit or guarantee.
- **OP-835 Centralised vs decentralised finance comparison and risk disclosure pack** — comparison CSV, risk disclosure and decision checklist.

Reference maps added: `data/reference/blockchain-fiat-monetisation-models.csv` (23 models) and `docs/blockchain-crypto-fiat-monetisation.md`. **Not financial, investment, tax or legal advice; crypto can lose all value.**

## Batch 009 — validation, data/API, DePIN, automation, localisation, agents and build-once products

The spreadsheet was extended append-only with **12 new opportunities OP-816–OP-827** in `data/extensions/2026-12-29-validation-live-data-build-once.csv`, and every one was built as a prototype:

- **OP-816 Product validation sprint tracker** — full-stack PWA tracker for opportunities, cheapest tests, costs, validation status, willingness-to-pay signals and evidence (2 passing DB tests).
- **OP-817 Commercial readiness scoring template pack** — CSV scorer and offline HTML scorecard.
- **OP-818 AI training-data licensing readiness pack** — rights-first data card/consent/outreach templates; no dataset included; not legal advice.
- **OP-819 Pay-per-query dataset API starter** — Python stdlib HTTP API with SQLite API-key metering, sample CSV, static docs and passing DB test; no production auth/TLS/billing or real dataset.
- **OP-820 DePIN hardware operations blueprint pack** — operations checklist, ROI template and risk disclosure; no yield claims.
- **OP-821 Automation-template marketplace starter pack** — JSON workflow blueprint, listing/pricing/security templates.
- **OP-822 Voice and activity data licensing rights pack** — consent script, rights inventory and data card; no personal data included; not legal/privacy advice.
- **OP-823 Localisation readiness and phrase pack** — starter EN/ES/FR phrases, locale checklist and metadata; native-speaker review required.
- **OP-824 Autonomous agent business experiment log** — experiment log and permission-boundary checklist; no autonomous external actions authorised.
- **OP-825 Build-once, sell-many product playbook** — playbook, channel matrix and launch checklist; no sales guaranteed.
- **OP-826 Short-form video hook, script and caption pack** — 30 hook starters and templates.
- **OP-827 Audiobook and AI narration release checklist pack** — release/rights checklists, distribution comparison and metadata template; not legal advice.

Related additions: `data/reference/creator-platforms.csv` (98 centralised/decentralised creator payout platforms), `docs/creator-platforms-and-monetisation.md`, `docs/blockchain-crypto-fiat-monetisation.md`, `docs/market-comparables-and-case-studies.md`, `commercial/channel-map.csv`, `commercial/validation-system/`, `commercial/live-data/`, `data/commercial-validation-tracker.csv`, `data/commercial-readiness-tracker.xlsx`, and the protocol build compiler (`scripts/compile_build.py`, `build-system/protocol-profiles.json`, `docs/protocol-builds.md`) supporting **nostr**, **blockchain**, **both** and **other** modes. Protocol compile matrix: **138 prototypes × 4 modes = 552 PASS** in `products/evidence/protocol-build-matrix.json`.

## Batch 008 — missing contracts, full-stack apps, visual/audio/video assets and blueprints

The spreadsheet was extended append-only with **20 new opportunities OP-796–OP-815** in `data/extensions/2026-12-29-contracts-fullstack-creative-blueprints.csv`, and every one was built as a prototype:

- **OP-796–OP-802 contract/policy starter packs**: client services, mutual NDA, website contract, subcontractor/SOW, licensing, privacy/terms/refund, freelance quote/scope-change — editable templates with explicit **not legal advice** disclaimers and checklists.
- **OP-803 Appointment and booking manager** and **OP-804 Expense claims and receipt register** — full-stack cross-platform PWA prototypes (responsive frontend, Python stdlib JSON API, SQLite, export, launchers, optional Docker blueprint, 2 passing DB tests each; 5 tests each after v3.0.0 production hardening).
- **OP-805–OP-807 visuals**: construction/trade stock illustration pack, social-media/listing template pack, SVG/UI dashboard component pack.
- **OP-808–OP-809 audio**: podcast/short-form sound pack and ambient music loop pack (original synthesized WAV).
- **OP-810 motion/video templates**: HTML/CSS/SVG caption, thumbnail, lower-third templates, storyboard and capture guide (no encoded MP4/WebM — no video encoder in this environment).
- **OP-811–OP-815 blueprints**: product launch, business process/SOP, website wireframe/landing, construction site inspection checklist/schematic, client onboarding/handover.
- **Engineering knowledge layer**: `engineering-knowledge/` adapts the Universal Document-to-Architecture protocol with source, building-block, requirement, relationship, gap, risk, decision, work-package, verification and traceability registries. Existing authoritative registries remain authoritative; proposals and structural checks are not called independent verification.

Current yield: **835 live products, 138 prototypes (16.53%), 2 specs, 695 ideas, 0 commercially released**. All 93 appended opportunities OP-743–OP-835 have prototypes. Original 742 baseline remains 45 prototypes (6.06%).

## Batch 007 — full-stack apps, creative assets, coverage and monetisation

**Batch 007 adds 8 prototypes (29 December 2026):**

- **OP-043 Online invoice management** and **OP-045 Contractor management application** — full-stack cross-platform PWA prototypes with responsive HTML/CSS/JS frontends, dependency-free Python 3 JSON APIs, portable SQLite databases, JSON export, Windows/macOS/Linux launchers, optional Docker blueprints and passing database-layer tests (2 each). Not browser-tested here because servers cannot be started in this iOS sandbox; v3.0.0 later added optional auth/TLS/security baseline (external audit still outstanding).
- **OP-052 WebAudio instrument & effect plugin pack** — browser-native synth pad, delay effect, demo and presets. Not a native VST/AU/AAX plugin; not auditioned here.
- **OP-100 Original game asset pack** — 8 SVG sprites, 4 tiles, static + animated backgrounds and 5 UI elements.
- **OP-142 Motion animation & video templates** — 4 animated SVG loops, 3 HTML/CSS motion templates and a storyboard. No encoded MP4/WebM because this environment has no video encoder.
- **OP-251 CAD/STL/DXF design bundle** — 9 STL meshes, 8 DXF profiles and 4 SVG design sheets.
- **OP-270 SVG icons, backgrounds and stock images** — 12 icons, 6 SVG backgrounds and 4 procedural PNG stock backgrounds.
- **OP-438 Original synthesized starter sample library** — 14 WAV SFX and 6 WAV loops; canonical OP-009 Poietek audit remains separate.

**Build yield and gaps:** 138 of 835 products have prototypes (**16.53%**); 45 of the original 742 baseline are prototypes (**6.06%**); all 93 appended opportunities have prototypes; 2 specs and 695 ideas remain unbuilt; **0 commercially released**. 14 of 14 categories and 19 of 19 subjects have at least one prototype. Full breakdown, alternatives analysis and what is missing: [`docs/gap-analysis.md`](docs/gap-analysis.md) and [`data/build-coverage-by-category.csv`](data/build-coverage-by-category.csv), [`data/build-coverage-by-subject.csv`](data/build-coverage-by-subject.csv), [`data/build-coverage-by-wave.csv`](data/build-coverage-by-wave.csv).

**Monetisation / adoption:** services first → productised bundles → narrow micro-SaaS → licensing; sell through own landing pages plus Etsy/Gumroad/GitHub/Product Hunt/LinkedIn/trade groups; compare with mass-adopted patterns (Excel/Google Sheets, Notion/Etsy templates, QuickBooks/Xero, YNAB, Toggl/Clockify, Zapier, Copilot/Cursor, Shopify, AppSumo, Product Hunt). Full playbook: [`docs/monetisation-and-adoption.md`](docs/monetisation-and-adoption.md); existing commercial roadmap: [`commercial/README.md`](commercial/README.md).

**Cross-platform/full-stack/design library:** [`docs/platform-compatibility.md`](docs/platform-compatibility.md), [`docs/fullstack-architecture.md`](docs/fullstack-architecture.md) and [`design-library/`](design-library/README.md) (templates, blueprints, schematics, designs and multiple-choice matrices). No product can run literally everywhere; Internet Explorer, legacy OS/browsers and native app-store builds are unsupported.

## 1. Executive summary

**Passive Incomes** is a public report and a working catalogue. It takes a large, sprawling commercial brainstorm — 88 original ideas expanded to 742 traceable opportunities across 14 commercial divisions — and turns it into a structured, navigable, buildable register.

The headline position is deliberately honest:

- There are **742 opportunities/components**, but **none is commercially released**. The original source snapshot has 718 `Not started` and 24 `Audit required` (existing assets or repository capabilities that still need auditing). Across the expanded live register, there are **138 prototypes**, **2 specifications**, **695 ideas**, **0 beta/built/released**. The 742 counts in baseline tables describe the unmodified source.
- **Batch 001 is published as prototypes.** Four locally tested workbooks and a bundle (`OP-001` timesheet and gross pay tracker, `OP-002` income and expenditure tracker, `OP-003` invoice draft and payment tracker, `OP-004` cash flow and profit calculator, and `OP-010` the finance starter bundle) live in [`products/`](products/README.md) with validation evidence and are linked from the [live build dashboard](registry/BUILD_STATUS.md). They have not yet passed native Excel compatibility testing, customer validation, rights review or checkout/delivery qualification.
- **Batch 002 is published as prototypes.** Four contractor administration workbooks (OP-008, OP-101, OP-103, OP-104) and one contractor starter bundle (OP-011) were locally tested and packaged. Blank-input workbooks also opened and re-saved in LibreOffice; native Excel compatibility, customer validation, applicable rights and delivery gates remain outstanding.
- The value is not in the number. The value is in **narrowing**: every item now has a stable ID, a category and subject, a proposed price range, a first revenue route, a market thesis, pros and cons, competitors, a validation action, a next action and a release gate.
- The items are grouped inside one **master** folder (`master/`): **14 category folders** (divisions), then **17 subject folders** (market segments) within them, then **one folder per product** — 742 product folders, each holding its own `README.md` record. Each subject folder also holds a list and a CSV.
- A **build register** (`registry/built-products.csv`) links each catalogue item to the repository or app built for it — so the list can be used to make things, store them digitally, and cite the repo that was built for it.

**The core recommendation is unchanged from the source portfolio:** commercialise individual capabilities now, while the larger ecosystem continues to mature. Do not wait for the ecosystem; do not try to launch all 742 at once.

> **Read this report as a map, not a guarantee.** All prices, timelines, adoption horizons and market theses are planning estimates or hypotheses from the source portfolio. Market capitalisation is not applicable to any of these unlisted concepts, and TAM/SAM/SOM are deliberately blank until assumptions are evidenced.

---

## 2. What was ingested

Two sources were absorbed and reconciled:

1. **The conversation “Monetising Existing Ideas”** — the full visible chat feed, including the initial organised portfolio of 88 opportunities, the expansion into additional areas (digital products, construction, science, sustainability, engineering, cybersecurity, education, industry verticals, financial technology, marketplaces, revenue methods, asset classes), and the final ingestion pass that produced the expanded register.
2. **The attached exports** — `Commercial_Portfolio_Master.xlsx` (11 worksheets, version 1) and `Commercial_Portfolio_All_Entries.csv` (921 rows × 35 columns).

The original 921-row CSV is preserved unmodified at [`data/source/Commercial_Portfolio_All_Entries.csv`](data/source/Commercial_Portfolio_All_Entries.csv).

### Source register reconciliation

| Record type | Rows | What it is |
|---|---:|---|
| Opportunity / component | 742 | Catalogue items `OP-001`–`OP-742` — the only rows that become items |
| Field / format | 41 | Delivery formats and channels (taxonomy) |
| Repository / business | 33 | Repository and business lineage |
| Revenue method | 30 | Revenue models and billing channels |
| Process stage | 24 | Execution roadmap stages |
| Additional mention / alias | 20 | Additional mentions that map to an existing opportunity ID |
| Asset class | 17 | Portfolio asset inventory |
| Division | 14 | The 14 commercial divisions |
| **Total** | **921** | |

Of the 742 opportunity rows:

- **567** are new granular opportunities from detailed feed ingestion;
- **175** are preserved original rows (88 original + 87 expanded);
- **0** are unresolved.

The 742 items decompose as **184 + 14 + 287 + 177 + 80** across the five delivery waves. All 742 carry a first revenue route, a market thesis, pros/cons, competitors, a validation action, a next action and a release gate. **Price data is present for 587 items (79%)**; the remaining 155 are intentionally blank where a numeric price is not yet meaningful.

---

## 3. Portfolio at a glance

| Measure | Value |
|---|---:|
| Opportunities / components | **742** |
| Categories (commercial divisions) | **14** |
| Subjects (market segments) | **17** |
| Launch waves | **5** |
| Revenue models in the reference register | **21** |
| Repository / business lineage records | **33** |
| Public sector indicators (context only) | **16** |
| Items marked launched | **0** |
| Items marked ready to launch | **0** |
| Commercial status: Not started / Audit required | **718 / 24** |

### Status is honest by design

| Commercial status | Items | Share |
|---|---:|---:|
| Not started | 718 | 96.8% |
| Audit required | 24 | 3.2% |
| Ready to launch | 0 | 0% |
| Launched | 0 | 0% |

**Readiness evidence** tells the same story: 651 items are *proposed expansion; not implemented*, 67 are *prior commercial idea; readiness unknown*, 18 are *repo capability documented; qualification needed*, and 6 are *existing asset reported; audit needed*.

### Prices and timelines

- **Price span (where listed):** £3 low to £2,500 high; median low £5, median high £100.
- **First revenue route:** paid pilot or first sale dominates (464 items, 62.5%), followed by first purchase at launch (184, 24.8%), commercial pilot/partner (80, 10.8%) and quote/first customer (14, 1.9%).
- **Billing:** monthly and licence-monthly models are the most common, alongside per-pack, per-download, per-course, per-project and commission/listing models.
- **Adoption horizons** range from 3–12 months for simple digital products to 1–5 years or *uncertain* for ecosystem-scale items.

### Launch waves

| Wave | Meaning | Planning horizon | Items | Share |
|---|---|---|---:|---:|
| **W1** | Digital products | 1–14 days (editorial review excepted) | 184 | 24.8% |
| **W2** | Paid services | Advertise within 1–7 days; deliver to scope | 14 | 1.9% |
| **W3** | Standalone software | 1–12 weeks | 287 | 38.7% |
| **W4** | Scalable platforms | 1–12 months | 177 | 23.9% |
| **W5** | Major ecosystems | 6 months to multi-year R&D | 80 | 10.8% |

**Analysis.** The portfolio is heaviest in W3 (standalone software), with a solid W1 base for near-term cashflow and a substantial W4/W5 tail for long-term optionality. W2 is tiny by count (14) but disproportionate by price — services such as small business websites, repository audits and workflow automation carry the highest per-customer price ranges and the fastest path to first revenue. The practical sequencing message is: *use W1/W2 to create cash and customer evidence while extracting W3 products from existing assets.*

---

## 4. How the portfolio is organised

The catalogue uses a two-level folder taxonomy:

- **Category = commercial division** (14). Each division describes a field of commercial activity and is the top-level folder.
- **Subject = market segment** (17). Each subject groups similar things. Some subjects span multiple categories; every category folder contains only the subjects that actually occur in it.

| # | Category | Scope | Subjects | Items |
|---:|---|---|---:|---:|
| 1 | [Digital products](master/digital-products/README.md) | Templates, trackers, printable resources, reference packs, original digital assets | 5 | 62 |
| 2 | [Software](master/software/README.md) | Scripts, utilities, IDE, QA, browser extensions, office suite, developer SDKs | 2 | 65 |
| 3 | [Artificial intelligence](master/artificial-intelligence/README.md) | Agents, models, knowledge assistants, AI teams, orchestration, chatbots | 1 | 11 |
| 4 | [Scientific intelligence](master/scientific-intelligence/README.md) | MAT, chemistry, physics, biology, materials, astronomy, archaeology, geology, nanotech | 3 | 70 |
| 5 | [Engineering](master/engineering/README.md) | CAD, CNC, electronics, robotics, digital twins, manufacturing, IoT, STEM kits | 4 | 74 |
| 6 | [Sustainability](master/sustainability/README.md) | SURPLUSFORGE, circular economy, waste, energy, water, resource efficiency | 1 | 29 |
| 7 | [Creative technology](master/creative-technology/README.md) | Poietek, Universal-Bridge, music, audio, graphics, photography, video, animation, AR/VR | 3 | 76 |
| 8 | [Education](master/education/README.md) | Children, adults, STEM, programming, construction revision, language, financial literacy | 3 | 41 |
| 9 | [Business technology](master/business-technology/README.md) | Ergynth, construction, transport, rail, finance, property, retail, logistics, health administration | 5 | 161 |
| 10 | [Infrastructure](master/infrastructure/README.md) | Cloud, cybersecurity, privacy, identity, IoT, agent communication, managed execution | 1 | 37 |
| 11 | [Gaming](master/gaming/README.md) | Original games, educational finance games, football strategy, original game assets | 1 | 3 |
| 12 | [Commerce](master/commerce/README.md) | E-commerce, stores, directories, job listings, industrial surplus, creative and knowledge marketplaces | 5 | 66 |
| 13 | [Research and development](master/research-and-development/README.md) | Low-bit, binary/ternary/quantum computing, scientific simulation, experimental systems | 1 | 45 |
| 14 | [Intellectual property](master/intellectual-property/README.md) | Publications, original designs, research assets, trade secrets and technology licensing | 1 | 2 |
| | **Total** | | **17 unique** | **742** |

### Concentration

The five largest categories account for **447 items (60.2%)**: Business technology (161), Creative technology (76), Engineering (74), Scientific intelligence (70) and Commerce (66). On the subject side, **Small business productivity (113)**, **Construction and infrastructure (74)** and **Creative audio (73)** are the three largest groups.

That concentration is a feature and a risk:

- **Feature:** it means the portfolio has real clusters where reusable assets (Ergynth, Aetherius ONE, Poietek, MAT, Universal-Bridge) can be commercialised repeatedly across variants.
- **Risk:** many "items" are components, features or variants inside one larger product (for example, dozens of timesheet and payroll features or dozens of spreadsheet components). The source workbook explicitly says the 742 entries include **individual components and overlapping commercial applications — not necessarily 742 independently saleable products**. Builders should bundle tightly related items into one product rather than treating every ID as a separate SKU.

---

## 5. Recommended first ten

The source portfolio's recommended launch sequence balances reusable assets, near-term paid services and standalone software. The same ten are reproduced here.

| Priority | ID | Opportunity | Proposed price | Origin | First action |
|---:|---|---|---|---|---|
| 1 | [OP-001](master/digital-products/construction-and-infrastructure/op-001-timesheet-and-pay-tracker/README.md) | Timesheet and pay tracker | £5–£20 per licence | Prior Powell tracker | Recover workbook; test formulas and create a purchase-ready version |
| 2 | [OP-005](master/scientific-intelligence/publications-and-intellectual-property/op-005-mat-digital-reference-book/README.md) | MAT digital reference book | £10–£30 per copy | MAT | Audit printable edition; check sources and publish a qualified edition |
| 3 | [OP-009](master/creative-technology/creative-audio/op-009-original-poietek-sound-packs/README.md) | Original Poietek sound packs | £5–£50 per pack | Poietek → Aetherius OS | Inventory original recipes and one-shots; render and verify pack |
| 4 | [OP-022](master/business-technology/small-business-productivity/op-022-small-business-website/README.md) | Small business website | £150–£500 per project | Ergynth | Define fixed scope, sample deliverable, quote and outreach |
| 5 | [OP-026](master/software/developer-tools/op-026-repository-and-software-audit/README.md) | Repository and software audit | £100–£500 per project | Aetherius ONE / Pi-Agent | Define fixed scope, sample output, price and first customer outreach |
| 6 | [OP-036](master/creative-technology/creative-audio/op-036-music-project-health-checker/README.md) | Music project health checker | £10–£40 per licence | Universal-Bridge → Aetherius OS | Extract read-only report; test representative source-safe projects |
| 7 | [OP-040](master/software/developer-tools/op-040-software-testing-and-verification-toolkit/README.md) | Software testing and verification toolkit | £20–£150 per licence | Pi-Agent → Aetherius ONE | Identify scoped feature; run release tests and package |
| 8 | [OP-027](master/business-technology/small-business-productivity/op-027-custom-business-workflow-automation/README.md) | Custom business workflow automation | £250–£1,000 per project | Ergynth | Define fixed scope, sample output, price and first customer outreach |
| 9 | [OP-011](master/business-technology/construction-and-infrastructure/op-011-contractor-management-bundle/README.md) | Contractor management bundle | £30–£100 per bundle | Construction experience | Validate customer need; define MVP and acceptance criteria |
| 10 | [OP-034](master/scientific-intelligence/scientific-intelligence/op-034-materials-comparison-tool/README.md) | Materials comparison tool | £5–£20 per month | MAT | Identify scoped feature; run release tests and package |

**Why these ten:** they mix low-price, fast digital products (1, 2, 3, 9), high-value services (4, 5, 8) and extractable software (6, 7, 10). Each is tied to an existing asset or direct industry experience. Each also has a clear, testable release gate.

### Execution programme from the source conversation

The source portfolio proposed three parallel workstreams rather than serial execution:

| Workstream | Suggested effort | What it covers |
|---|---:|---|
| Immediate income | 40% | Digital products, websites, business services and customer contracts |
| Software commercialisation | 35% | MAT, Poietek, Universal-Bridge, Ergynth and Aetherius ONE product extraction |
| Long-term ecosystem growth | 25% | Genesis, Aetherius OS, Hive Mind, Agent-Bridge and strategic research |

The source conversation also tested an **illustrative revenue scenario** — 50 digital sales/month, 8 service clients/month and 75 subscribers — giving about **£4,523.75/month gross (£54,285/year)**. That was explicitly a scenario, not a forecast, and it excludes tax, fees, refunds, operating costs and acquisition costs. It is noted here only to show the arithmetic shape the portfolio was aiming at: several small revenue lines, not one silver bullet.

---

## 6. Market evidence, market sizing and commercial assessment

### Evidence is context, not TAM

The source workbook records **16 public sector indicators** (as of 28 December 2026), each with a source link and a limitation. They are reproduced with anchors in [`docs/market-evidence.md`](docs/market-evidence.md). In summary:

| ID | Indicator | Reported value | Period |
|---|---|---:|---|
| MKT-01 | UK small businesses (0–49 employees) | 5,640,000 | Start of 2025 |
| MKT-02 | Construction SMEs | 885,000 | Start of 2025 |
| MKT-03 | Businesses using AI (10+ employees) | 35% | 2026 |
| MKT-04 | Construction businesses reporting AI use (10+ employees) | 13% | 2026 |
| MKT-05 | Digital and Technologies sector companies | 107,082 | 2024 |
| MKT-06 | Digital and Technologies sector turnover | £408bn | 2024 |
| MKT-07 | Digital sector gross value added | £177.2bn | 2024 (provisional) |
| MKT-08 | Creative industries gross value added | £145.8bn | 2024 (provisional) |
| MKT-09 | Cybersecurity sector annual revenue | £13.234bn | 2025 report |
| MKT-10 | Gross domestic R&D expenditure | £79.4bn | 2024 |
| MKT-11 | Business R&D expenditure | £55.6bn | 2024 |
| MKT-12 | Schools in England | 24,499 | 2025/26 |
| MKT-13 | Pupils of all ages (England) | 8,920,227 | January 2026 |
| MKT-14 | Low-carbon and renewable energy economy turnover | £77bn | 2024 (estimate) |
| MKT-15 | Businesses reporting low-carbon / renewable energy activity | 118,000 | 2024 |
| MKT-16 | Game software consumer expenditure (UK) | £6.03bn | 2025 |

**Read these carefully.** The indicators come from different methods, populations and periods; they overlap; they are not product-level addressable markets; and they must not be summed. None is a market capitalisation. No item in the catalogue asserts a market cap — all say `N/A — no listed equity`.

### Sizing is intentionally blank

For all 742 items:

- **TAM / SAM / SOM (£/yr):** empty.
- **Market sizing input status:** `Missing assumptions`.
- **Product-specific market size:** `Not researched; see sizing inputs`.
- **Market cap:** `N/A — no listed equity`.

This is a deliberate integrity choice: a made-up TAM would be worse than no TAM. The catalogue instead records the *evidence IDs* that give broad context and leaves the sizing model to be completed with real assumptions and customer evidence.

### Every item carries a commercial assessment

The 742 items reduce to a manageable set of **market-segment theses** — repeated patterns of customers, scope, pros, cons, alternatives and validation actions. Each item page spells out these fields. Examples of the segment logic:

| Subject | Core thesis | Typical risks | Typical validation |
|---|---|---|---|
| Small business productivity | Reduce repetitive administration and improve financial/operational visibility | Crowded category; support burden; data accuracy and retention | Interview businesses; test a paid fixed-scope sample |
| Construction and infrastructure | Industry-specific hours, records and admin, using existing industry knowledge | Fragmented workflows; payroll accuracy; compliance-sensitive claims; price sensitivity | Demonstrate a workflow to 5–10 contractors; confirm willingness to pay |
| Creative audio | Solve a specific music-production or audio-asset problem | Crowded sound-pack/DAW market; audio quality; hardware interoperability; rights | Demo original assets; verify DAW compatibility or audio quality |
| Developer tools | Improve repeatable integration, testing, audit and build workflows | Open-source alternatives; security burden; developer trust and compatibility | Pilot on clean repositories; compare time saved, success rate, cost and false positives |
| Scientific intelligence | Provide structured, qualified reference material and searchable comparisons | Scientific accuracy, source rights, maintenance, academic credibility | Audit a narrow data slice; validate against authoritative science and interview buyers |
| Engineering and physical products | Provide specialised designs, parts, tools or engineering automation | Prototype cost, testing, safety, accuracy, manufacturing and support | Validate design rights, prototype performance, manufacturing cost and buyer need |
| Commerce and marketplaces | Connect a focused group of buyers and sellers; earn on transactions/services | Two-sided acquisition, payments, moderation, trust and unit economics | Validate both sides with a narrow community and paid pilot |
| Sustainability and industrial efficiency | Reduce waste, energy use and resource cost for industrial users | Long sales cycles; measurement credibility; integration and safety | Narrow assessment with a defined scope and a measurable savings case |
| Education | Provide targeted learning materials or professional-development tools | Free resources; curriculum fit; child privacy | Test learning objectives with educators/parents; collect paid-demand evidence |
| Cybersecurity and digital infrastructure | Protect data, identities, software supply chains and agent execution | Security burden; compliance; trust; changing threat landscape | Threat-model review, security tests and a controlled pilot |

These are **hypotheses to test**, not conclusions.

---

## 7. Revenue models and repository lineage

### Revenue models

The register carries **21 revenue models** (plus 30 revenue-method records in the raw source) — see [`docs/revenue-models.md`](docs/revenue-models.md). They span:

- **Direct sales, bundles and upgrades, subscriptions**;
- **Commercial licensing, enterprise/OEM licensing, white-label services**;
- **API usage, hosting and infrastructure, managed services**;
- **Marketplace commissions, professional services, consulting and assessment, maintenance and support**;
- **Training, publishing royalties, data access, advertising and affiliates**;
- **Manufacturing royalties, sponsorship, franchising, research grants, technology partnerships**.

Most items suggest a primary route and a billing model. The source portfolio's first-revenue routes are dominated by *paid pilot or first sale* (464 items) — a reminder that evidence of a paying customer is the point, not the existence of a price list.

### Repository and business lineage

The catalogue names **33 repositories, products and businesses** in [`docs/repository-lineage.md`](docs/repository-lineage.md). These are the origins and canonical owners behind many items, including Agent-Bridge, Agent-Bridge-Comm, Hive Mind, Aetherius ONE, Aetherius OS, Ergynth, Genesis, Genesis-Model, IDE-Workspace, MAT, Pi-Agent, Poietek, Universal-Bridge, Veyra, Niche Platform, Aetherial Platform, Aetherial, Aetherium, Web Platform, Self-Building AI, Aetherion Engine, QVA-Merged, Quantum OS, VirtualAssistant, Crossplatform Multiplatform, CryptoMonopoly, LedgerLands, Football Card Game, The Architecture of Shadows, GitHub Markdown Syntax, Athena, SURPLUSFORGE and Sifdat.

Key principles recorded in the source:

- **Sifdat remains retired.** No storefront or brand revival is planned.
- **Absorbed repositories retain their commercial potential through their canonical parent project**, rather than being restarted as independent businesses.
- Repository names are lineage labels, not proof of readiness. No repository URL is asserted in the lineage table; actual repository links belong in the build register once a build exists.

---

## 8. How the list becomes buildable things

The second purpose of this repository is practical: **to be used to make the things on the list, store them digitally, or at least cite the repository that was built for it.**

### The record for each item

Every product has its own folder and a dedicated `README.md` page with machine-readable front matter and a human-readable body. For example, [`OP-001`](master/digital-products/construction-and-infrastructure/op-001-timesheet-and-pay-tracker/README.md) records:

- **Who it is for:** UK contractors, agency workers, site supervisors and small contractors.
- **Price:** £5–£20 per licence.
- **Planning estimates:** developed in 1 day, launched in 1–2 days, adoption in 3–12 months.
- **Source status:** `Audit required` — earlier asset reported; audit needed. A separately constructed local prototype is tracked in the live registry.
- **First action:** recover the workbook, test the formulas and create a purchase-ready version.
- **Release gate:** quality, rights, customer demand and a checkout/delivery test.

### The build loop

1. **Choose an item** from a subject folder.
2. **Read its validation action, next action and release gate.**
3. **Do the smallest sufficient validation** (a demo, a pilot, a preview, a fixed-scope quote).
4. **Build it** under `products/<OP-ID>/` or in its canonical repository; link the actual artifact or exact implementation.
5. **Register it** in [`registry/built-products.csv`](registry/built-products.csv):
   `Build status · Repository URL · Artifact or app URL · Built by · Built at · Notes`.
6. **Regenerate** (`python3 scripts/build_catalog.py`) or open the *Register a built item* issue. The link appears in the item page, the subject list, the category overview and the combined catalogue CSV.
7. **Cite it** using the citation block on the item page — either citing the catalogue record (before a build exists) or the repository that was built for it.

### Status vocabulary

`idea` → `spec` → `building` → `prototype` → `beta` → `built` → `released`; or `archived` / `blocked`.

The register originally started with all items at `idea`. See the [live build dashboard](registry/BUILD_STATUS.md) for current implementation counts and [the product library](products/README.md) for artifacts.

### Citation pattern

- **Not yet built:** cite the catalogue item and the repo URL, e.g.  
  `Powell, J. Passive Incomes (catalogue item OP-036). https://github.com/jayprophit/passive-incomes`
- **Built:** cite the implementation repository and note the catalogue ID it came from.

---

## 9. Data quality, integrity and limitations

### What is solid

- The 742 opportunity IDs are unique (`OP-001`–`OP-742`), contiguous, and every one maps to exactly one division and one market segment.
- The 921-row source decomposes cleanly into 742 opportunities + 179 context/alias rows.
- Every opportunity has a non-empty first revenue route, market thesis, pros, cons, competitors, validation action, next action and release gate.
- The catalogue generator is reproducible from the source CSV with no third-party dependencies.

### What is uncertain or incomplete

- **Market sizing is missing for every item.** No TAM/SAM/SOM is asserted.
- **155 items have no price** (mostly upstream research, ecosystem, infrastructure or context-heavy items).
- **Overlaps and components are real.** Many "items" are features of the same product family; the correct build unit is often a bundle rather than a single ID.
- **The feed itself is a planning artefact.** It contains estimates and hypotheses generated in a conversation, not audited financials. Some source evidence is dated 2026; always check the live source.
- **Provenance labels** (for example `Expanded commercial catalogue`, `Detailed feed ingestion`) trace which discussion produced each item, but they are not a legal title chain.

### Responsible-use notes

- **Financial items:** keep to recordkeeping, analysis, simulation and education. Do not promise returns or operate live trading/investment without the necessary qualification and regulatory permissions.
- **Health-adjacent items:** non-diagnostic scheduling, records and administration only.
- **Construction, transport and rail:** do not present any unqualified tool as safety-critical. The rail accident pattern tracker concept is research/infrastructure analytics, not a certified safety system.
- **AI, security and data items:** apply privacy, security, licensing and human-review controls before handling third-party data.
- **Anything physical:** validate design rights, prototype performance, manufacturing cost, product safety and buyer need before scaling.
- **Children/education:** consider child privacy, safeguarding and curriculum fit.

---

## 10. Repository design

| Path | Contents |
|---|---|
| [`REPORT.md`](REPORT.md) | This public report |
| [`README.md`](README.md) | Entry point, folder guide, categories, build loop |
| [`master/`](master/README.md) | Master library: 14 category folders → 17 subject folders → 742 product folders (one `README.md` each) |
| [`data/passive-incomes-catalog.csv`](data/passive-incomes-catalog.csv) | Clean 742-row catalogue with build-tracking columns and product folder paths |
| [`data/source/Commercial_Portfolio_All_Entries.csv`](data/source/Commercial_Portfolio_All_Entries.csv) | Original 921-row register, unmodified |
| [`data/divisions.csv`](data/divisions.csv) / [`data/subjects.csv`](data/subjects.csv) | Category and subject indexes with counts |
| [`docs/market-evidence.md`](docs/market-evidence.md) | 16 sourced indicators + caveats |
| [`docs/revenue-models.md`](docs/revenue-models.md) | 21 revenue models |
| [`docs/repository-lineage.md`](docs/repository-lineage.md) | 33 repository/business records |
| [`docs/methodology.md`](docs/methodology.md) | Ingestion, reconciliation, maintenance and provenance |
| [`docs/build-guide.md`](docs/build-guide.md) | How to turn an item into a product and register it |
| [`docs/data-dictionary.md`](docs/data-dictionary.md) | Every column, status and field explained |
| [`products/`](products/README.md) | Product library keyed by permanent ID — 138 prototypes across Batches 001–011: workbooks, bundles, ZIP packages, full-stack apps, CAD/design/audio/motion assets, contracts/blueprints and test evidence |
| [`products/evidence/batch-007-manifest.json`](products/evidence/batch-007-manifest.json) / [`batch-008-manifest.json`](products/evidence/batch-008-manifest.json) | Artifact hashes and checks for Batches 007–008 |
| [`engineering-knowledge/`](engineering-knowledge/README.md) | Source/building-block/requirement/gap/work-package/verification registries and traceability matrix |
| [`docs/gap-analysis.md`](docs/gap-analysis.md) | Coverage/gap analysis by category, subject, wave and alternatives |
| [`docs/monetisation-and-adoption.md`](docs/monetisation-and-adoption.md) | Pricing, channels, launch plan, mass-adoption playbook and comparables |
| [`docs/platform-compatibility.md`](docs/platform-compatibility.md) / [`docs/fullstack-architecture.md`](docs/fullstack-architecture.md) | OS/device/browser matrix and full-stack PWA+API+SQLite blueprint |
| [`design-library/`](design-library/README.md) | Templates, blueprints, schematics, design tokens/wireframes and multiple-choice matrices |
| [`scripts/build_coverage.py`](scripts/build_coverage.py) / [`scripts/build_creative_assets.py`](scripts/build_creative_assets.py) | Coverage table generator and Batch 007 asset generator |
| [`registry/built-products.csv`](registry/built-products.csv) | Build register — implementation repository, artifact and status per item |
| [`registry/BUILD_STATUS.md`](registry/BUILD_STATUS.md) | Live build dashboard — status counts and artifact links |
| [`registry/asset-audit-queue.csv`](registry/asset-audit-queue.csv) | Existing-asset audit candidates and candidate canonical repositories |
| [`tests/test_catalog_safety.py`](tests/test_catalog_safety.py) | Regression tests for non-destructive regeneration and ID safety |
| [`scripts/build_catalog.py`](scripts/build_catalog.py) | Reproducible catalogue generator (Python standard library only) |
| [`scripts/build_starter_workbooks.mjs`](scripts/build_starter_workbooks.mjs) | Batch 001 workbook generator (requires the external `@oai/artifact-tool` runtime) |
| [`LICENSE`](LICENSE) | MIT licence |

### Folder shape

```text
master/                      catalogue: category → subject → product record
  README.md
  <category>/
    README.md
    <subject>/
      README.md
      entries.csv
      <product-folder>/
        README.md

products/                    published build artifacts keyed by permanent ID
  README.md
  OP-001/
    README.md
    OP-001_Timesheet_and_Gross_Pay.xlsx
  ...
  evidence/                  batch manifests and test evidence
```

---

## 11. Conclusions and next steps

1. **The portfolio is rich but over-broad.** 742 entries is a library, not a plan. The catalogue's job is to make narrowing easy.
2. **Start with the first ten.** They are chosen to combine fast digital products, paid services and extractable software from existing assets.
3. **Validate before building.** Every item has a validation action and a release gate. Do those first; do not assume the price list is evidence of demand.
4. **Bundle components into products.** Treat the IDs as capabilities, not necessarily separate SKUs.
5. **Record what gets built.** Use the build register so the catalogue becomes a living index, and cite the repo that was built for each item.
6. **Fill the gaps honestly.** Where market sizing, price or readiness is missing, leave it missing until evidence exists.

**Next steps for this repository:**

- [x] Publish and register Batch 001 prototypes (`OP-001`–`OP-004`, `OP-010`) with test evidence and a live build dashboard.
- [ ] Complete native Excel compatibility testing, customer validation, rights checks and checkout/delivery qualification for Batch 001 before any commercial release.
- [x] Build and register Batch 002 (mileage/fuel/vehicle expense calculator, equipment and asset register, training and certification tracker, contractor administration workbook and reusable bundle).
- [ ] Complete native Excel compatibility, customer validation, rights review and delivery qualification for Batch 002.
- [ ] Set `Audit required` items to `spec` or `building` only after their audit is done; record candidate repositories in `registry/asset-audit-queue.csv`.
- [ ] Replace `Missing assumptions` with documented TAM/SAM/SOM workings for the top-priority items.
- [x] Publish Batch 007 full-stack prototypes (`OP-043`, `OP-045`) and creative asset packs (`OP-052`, `OP-100`, `OP-142`, `OP-251`, `OP-270`, `OP-438`); publish gap analysis, monetisation playbook, platform compatibility, full-stack architecture and design library.
- [ ] Complete browser/HTTP testing for OP-043/OP-045; CAD/slicer, audio/DAW and game-engine manual review for Batch 007 asset packs; quality review record for the 8 new prototypes.
- [ ] Add repository URLs to the lineage register only where a real, public repository exists.

---

## 12. Citation and licence

**Cite this report / catalogue:**

> Powell, Jonathan. *Passive Incomes: public report and buildable catalogue of 835 income-generating opportunities* (v3.1.0, 29 December 2026). https://github.com/jayprophit/passive-incomes

Machine-readable metadata: [`CITATION.cff`](CITATION.cff).

**Licence:** [MIT](LICENSE) © 2026 Jonathan Powell. Use it, build on it, sell what you build; attribution is appreciated, and there is no warranty.

---

*This report is a planning and organisational resource. It is not financial, legal, tax, security or professional advice. Verify all figures, rights and regulatory boundaries before acting.*

