# Passive Incomes — Product portfolio and build system

Browse income ideas, download prototypes and see which checks each product still needs. Prices, demand and timelines are planning estimates.

<!-- live-portfolio:start -->
[![Catalogue](https://img.shields.io/badge/catalogue-882_opportunities-green)](master/README.md)
[![Prototypes](https://img.shields.io/badge/prototypes-194%2F882-orange)](registry/BUILD_STATUS.md)

**194 prototype entries out of 882 opportunities** (22.00%). The catalogue also tracks 2 specifications, 686 ideas and 0 commercial releases.

[Browse 14 categories and 19 subjects](master/README.md) or [check each build](registry/BUILD_STATUS.md). Several entries share an implementation.
<!-- live-portfolio:end -->

[![Public report](https://img.shields.io/badge/public_report-REPORT.md-blue)](REPORT.md)
[![License](https://img.shields.io/badge/license-MIT-lightgrey)](LICENSE)
[![Cross-platform](https://img.shields.io/badge/platforms-Windows_%7C_macOS_%7C_Linux_%7C_iOS_%7C_Android-blue)](docs/platform-compatibility.md)

## Start here

**New:** see [`PLATFORM.md`](PLATFORM.md) for the full-stack platform prototypes (OP-881, OP-882), reusable templates, requirement traceability and repository reorganisation notes.

| I want to… | Open |
|---|---|
| Plan a shoot or try 3D props, transition masks and sound effects | [Signal Harbour downloads and two shot lists](scripts/design020/README.md) |
| Design six plant markers or run a paper bridge experiment | [Plotmarks and Paper Bridge Lab](scripts/fieldlab/README.md) |
| Hand over a job, review training and track hired equipment | [Site Desk and its four fillable forms](docs/site-desk.md) |
| Record a stay, hand over keys and check a balance | [Staybook and five fillable forms](products/staybook/README.md) |
| Record shifts, compare overtime and export reports | [Shiftbook and 13 report components](docs/shiftbook.md) |
| Build or qualify the next item | [Prioritised build queue](registry/BUILD_QUEUE.md) |
| Screen and refine every product | [Quality and verification standard](quality/README.md) |
| View the eight non-transactional product offer previews | [Local product previews](commercial/offer-previews/README.md) |
| Prepare the first sale without claiming release | [Commercial launch candidates](docs/launch-candidates.md) |
| Plan pricing, bundles, channels and recurring revenue | [Commercialisation roadmap and offer register](commercial/README.md) |
| Review product refinement and qualification | [Quality standard](docs/product-quality-standard.md) · [Quality register](registry/product-quality-register.csv) |
| Track actual implementation progress | [Live status dashboard](registry/BUILD_STATUS.md) |
| Open generated workbooks, design packs and software | [Product library](products/README.md) |
| Recover and cite existing project capabilities | [Existing-asset audit queue](registry/asset-audit-queue.csv) |
| Browse financial, property, online business and creator models | [Commercial coverage index](docs/asset-and-online-business-coverage.md) |
| Understand the system and data flow | [System architecture](docs/architecture.md) |
| Browse all opportunities | [Commercial catalogue](master/README.md) |
| Read the commercial analysis | [Public report](REPORT.md) |

The original catalogue paths and opportunity IDs are preserved. `master/` is the generated catalogue; `products/` contains actual deliverables. The registry is the authoritative build stage record. No new business brand is assumed.

---

## What this repository is

`passive-incomes` turns a large commercial brainstorm into something that can actually be worked through:

- **A public report** ([`REPORT.md`](REPORT.md)) summarising the portfolio, its structure, the delivery waves, the evidence and the caveats.
- **A browsable master library** under [`master/`](master/README.md) — a **master** folder containing one folder per **category** (commercial division), one folder per **subject** (market segment) inside that, and one folder per **product** inside that. Each product folder holds its own `README.md` record.
- [Machine-readable data](data/README.md) includes the original 921-row register, the live catalogue and category and subject indexes.
- **A product library** under [`products/`](products/README.md) — published build artifacts keyed by permanent opportunity ID. Batches 001–011 contain the original workbooks, bundles, template/design/online-business packages and quality refinements; **Batch 007** adds 8 further prototypes (OP-043 and OP-045 full-stack cross-platform PWA apps; OP-052 WebAudio plugin/instrument pack; OP-100 game asset pack; OP-142 motion templates; OP-251 CAD/STL/DXF design bundle; OP-270 SVG icons/stock images; OP-438 synthesized sample library), as part of the first 138 prototype entries; two existing canonical assets are specified and linked, not duplicated. Batch 008 adds 20 further prototypes (OP-796–OP-815: contract/policy starter packs, two full-stack apps, stock/visual/audio/motion asset packs and business blueprints); Batch 009 adds 12 validation/data/API/DePIN/automation/localisation/agent/build-once prototypes (OP-816–OP-827); Batch 010 adds 8 blockchain/crypto/fiat/NFT/DeFi/staking/mining/paper-trading prototypes (OP-828–OP-835). The first 93 additions (OP-743–835) have prototypes.
- **Engineering knowledge layer:** see [`engineering-knowledge/`](engineering-knowledge/README.md) for source, building-block, requirement, gap, work-package and traceability registries (adapted Universal Document-to-Architecture protocol; existing authoritative registries remain authoritative).
- **Cross-platform and full-stack:** see [`docs/platform-compatibility.md`](docs/platform-compatibility.md) (OS/device/browser matrix), [`docs/fullstack-architecture.md`](docs/fullstack-architecture.md) (PWA + Python stdlib API + SQLite pattern) and [`design-library/`](design-library/README.md) (templates, blueprints, schematics, designs and multiple-choice matrices).
- **A build register** ([`registry/built-products.csv`](registry/built-products.csv)) — the place to record the repository or app that implements each item, so every entry can cite the repo that was built for it — with a [live build dashboard](registry/BUILD_STATUS.md) and an [existing-asset audit queue](registry/asset-audit-queue.csv).
- **Reference registers** under [`docs/`](docs/) — market evidence, revenue models, repository lineage, methodology and a build guide.

Each opportunity has a permanent ID. Prototypes include downloadable assets, applications and components that can share a common product.

### How to read the figures

A prototype count measures implementation. Independent review, customer validation and commercial release have separate gates. The original snapshot recorded 718 entries as `Not started` and 24 as `Audit required`. [Scope, caveats and responsible use](#scope-caveats-and-responsible-use) explains the estimates.

---

## Scope expansion — 29 December 2026

The original 921-row Excel/CSV snapshot is unchanged. The append-only intake adds 25 investment/property/entrepreneurship opportunities (OP-743–OP-767), 28 content/online-business/plugin opportunities (OP-768–OP-795), 20 contract/full-stack/creative/blueprint opportunities (OP-796–OP-815), 12 validation/commercialisation/data/API/DePIN/automation/localisation/agent/build-once opportunities (OP-816–OP-827) and 8 blockchain/crypto/fiat/NFT/DeFi/staking/mining/paper-trading opportunities (OP-828–OP-835). The [240-reference coverage index](registry/commercial-coverage.csv) separates asset classes and business-model families from concrete product builds; [coverage overview](docs/asset-and-online-business-coverage.md). All remaining descriptive statistics about 742 entries refer to the original portfolio baseline. All 93 appended opportunities (OP-743–OP-835) have prototypes. A further 47 records (OP-836–882) extend the catalogue. See the [new platform builds](PLATFORM.md) and [design batch](scripts/design014/README.md).

### v3.1.0 additions — blocker reduction and native evidence

- **Stable LibreOffice Calc qualified (scoped):** GitHub Actions runner executed `LibreOffice 26.2.7.3 620(Build:3)` on the 10 licensed delivery editions / 8 workbooks: **140/140 checks, 0 formula errors** across documented + adverse scenarios. Evidence: `quality/dispositions/spreadsheet-native/stable-libreoffice-rehearsal.json`. Microsoft Excel/iPad and GUI/device qualification remain open (protocol: `quality/dispositions/spreadsheet-native/excel-ipad-qualification-protocol.md`).
- **Original 3D interchange samples added:** OP-100 now contains GLB, GLTF and OBJ unit-cube models; OP-251 contains a 3MF unit-cube model. Parse/container checks: `quality/format-samples-validation.json` (4/4 structural PASS). Engine/slicer/manufacturing qualification is still outstanding.
- **Security baseline self-check:** `scripts/security_self_check.py` reports 0 secret-pattern findings and all 7 hardened apps have baseline controls; report `quality/security-self-check.json` (not an external audit).
- **External-review packs:** `legal/counsel-review-brief.md` and `quality/security-review-brief.md` make the remaining legal and penetration-test blockers actionable.
- **Still human/external blockers:** real customer evidence/sales, Microsoft Excel/iPad and physical-device tests, external penetration test/security audit, qualified legal/tax/privacy review, primary-source verification of platform/crypto terms, hosted checkout, native VST3/AU/CLAP/LV2 builds, encoded MP4/WebM production assets and independent product acceptance. These cannot be truthfully removed by repository edits.

### v3.0.0 additions — product-business foundations, hardening and gap closure

- **Production hardening:** all 7 built full-stack apps (OP-043, OP-045, OP-803, OP-804, OP-816, OP-819, OP-828) gained optional auth, security headers/CSP, rate limiting, TLS option, fail-closed startup validation, validated JSON restore and production tests. Not externally audited or penetration-tested — see [`docs/production-hardening.md`](docs/production-hardening.md).
- **All catalogue gaps covered at topic level:** Batch 011 builds 8 existing opportunities across the previously zero-coverage categories/subjects — Sustainability (OP-054, OP-124), Scientific intelligence (OP-034, OP-055), Infrastructure (OP-048, OP-136), Research & development (OP-085, OP-088). At Batch 011, **138 prototypes / 835 opportunities (16.53%)**, all 14 categories and 19 subjects with ≥1 prototype, 695 ideas, 2 specs, 0 releases.
- **Verification:** [`verification/`](verification/README.md) claims register, source register, 98 creator-platform rows and 23 blockchain-model rows pending primary-source/legal review; offline checker only.
- **Legal/rights/privacy/compliance/governance/consensus:** [`legal/`](legal/README.md) policy templates, data/IP registers, compliance register, UK/EU/US starting checklists, charter, consensus/decision model, incident response. **Not legal advice.**
- **Commercial infrastructure:** [`commerce/`](commerce/README.md) product hypotheses, pricing calculator, licence-key tool, support/refund/SLA, launch plan, analytics/tax templates.
- **Product-quality reviews:** [`quality/`](quality/README.md) hardening review, gap review record and production/accessibility/content checklists.
- **Protocol builds:** required-file validation strengthened; 138 × 4 = 552 compiled PASS; [`docs/protocol-security-review.md`](docs/protocol-security-review.md) lists the outstanding runtime/audit gates.
- **Still missing:** real customers, sales evidence, external audits, legal/tax review, browser/device E2E, hosted checkout and live data feeds.

### v2.0.0 additions — creator platforms, blockchain/fiat and protocol build modes

- **Creator payout platform directory (98 entries, centralised + decentralised)** with monetisation methods, formats and due-diligence notes: [`data/reference/creator-platforms.csv`](data/reference/creator-platforms.csv) and guide [`docs/creator-platforms-and-monetisation.md`](docs/creator-platforms-and-monetisation.md).
- **Blockchain / cryptocurrency / fiat / NFT / DeFi / compounding / staking / minting / mining / scalping / AI trading register (23 models, centralised + decentralised)**: [`data/reference/blockchain-fiat-monetisation-models.csv`](data/reference/blockchain-fiat-monetisation-models.csv) and risk-aware guide [`docs/blockchain-crypto-fiat-monetisation.md`](docs/blockchain-crypto-fiat-monetisation.md). **Not financial advice; no yield or profit is guaranteed.**
- **Protocol build compiler**: `python3 scripts/compile_build.py --all --mode all --out build-out` compiles every prototype with **nostr**, **blockchain**, **both** or **other** adapters (read-only/inert by default, no embedded keys, no automatic transactions/publishing). Matrix: [`products/evidence/protocol-build-matrix.json`](products/evidence/protocol-build-matrix.json) — 138 prototypes × 4 modes = 552 PASS; guide: [`docs/protocol-builds.md`](docs/protocol-builds.md).
- **Validation and live-data scaffolds**: CSV + XLSX tracker for the 835-opportunity snapshot, 14-day validation system, channel map, comparables/review-pattern guide and an offline live-signal pipeline (no scraping/network) under [`commercial/`](commercial/README.md).

## Quick start

| If you want to… | Go to |
|---|---|
| Read the whole story, numbers and analysis | [`REPORT.md`](REPORT.md) |
| Browse every category and subject | [`master/README.md`](master/README.md) |
| Pick something to build first | [Recommended first ten](#recommended-first-ten) |
| Read one product in full | e.g. [`master/digital-products/construction-and-infrastructure/op-001-timesheet-and-pay-tracker/README.md`](master/digital-products/construction-and-infrastructure/op-001-timesheet-and-pay-tracker/README.md) |
| Download tabular data | [`data/passive-incomes-catalog.csv`](data/passive-incomes-catalog.csv) |
| See how the catalogue was produced | [`docs/methodology.md`](docs/methodology.md) |
| Browse built prototypes | [`products/README.md`](products/README.md) |
| Track all build progress | [`registry/BUILD_STATUS.md`](registry/BUILD_STATUS.md) |
| Register a repository you built | [`registry/README.md`](registry/README.md) |
| Understand a field or status value | [`docs/data-dictionary.md`](docs/data-dictionary.md) |
| Review build yield, coverage and gaps | [`docs/gap-analysis.md`](docs/gap-analysis.md) |
| Plan monetisation, sales and mass adoption | [`docs/monetisation-and-adoption.md`](docs/monetisation-and-adoption.md) |
| Check OS/device/browser compatibility | [`docs/platform-compatibility.md`](docs/platform-compatibility.md) |
| Reuse templates, blueprints, schematics, designs, choices | [`design-library/README.md`](design-library/README.md) |
| Browse ingested organisation, IP, economic and commercial ecosystem registers | [`data/reference/income-ideas-list/README.md`](data/reference/income-ideas-list/README.md) · [`docs/income-ideas-list-ingest.md`](docs/income-ideas-list-ingest.md) |
| Apply the universal document-to-architecture protocol | [`engineering-knowledge/UNIVERSAL_DOCUMENT_TO_ARCHITECTURE_ENGINEERING_PROTOCOL_v1.0.md`](engineering-knowledge/UNIVERSAL_DOCUMENT_TO_ARCHITECTURE_ENGINEERING_PROTOCOL_v1.0.md) · [`engineering-knowledge/universal/README.md`](engineering-knowledge/universal/README.md) |
| Harden a prototype for staging/production | [`docs/production-hardening.md`](docs/production-hardening.md) · [`quality/hardening-review.md`](quality/hardening-review.md) |
| Verify research, platform terms and claims | [`verification/README.md`](verification/README.md) · [`docs/verification-and-evidence.md`](docs/verification-and-evidence.md) |
| Review legal, privacy, compliance, governance and consensus | [`legal/README.md`](legal/README.md) · [`docs/legal-and-governance.md`](docs/legal-and-governance.md) |
| Set up commercial infrastructure, pricing and licences | [`commerce/README.md`](commerce/README.md) · [`docs/commercial-infrastructure.md`](docs/commercial-infrastructure.md) |
| Review protocol build security | [`docs/protocol-security-review.md`](docs/protocol-security-review.md) |
| Find creator payout platforms and ways to monetise content | [`docs/creator-platforms-and-monetisation.md`](docs/creator-platforms-and-monetisation.md) · [`data/reference/creator-platforms.csv`](data/reference/creator-platforms.csv) |
| Review blockchain, crypto, fiat, NFT, DeFi and trading monetisation (with risk warnings) | [`docs/blockchain-crypto-fiat-monetisation.md`](docs/blockchain-crypto-fiat-monetisation.md) · [`data/reference/blockchain-fiat-monetisation-models.csv`](data/reference/blockchain-fiat-monetisation-models.csv) |
| Compile builds with nostr, blockchain, both or custom protocol modes | [`docs/protocol-builds.md`](docs/protocol-builds.md) · [`scripts/compile_build.py`](scripts/compile_build.py) |
| Run an evidence-first validation sprint | [`commercial/validation-system/README.md`](commercial/validation-system/README.md) · [`data/commercial-validation-tracker.csv`](data/commercial-validation-tracker.csv) · [`data/commercial-readiness-tracker.xlsx`](data/commercial-readiness-tracker.xlsx) |
| Monitor permitted live signals locally | [`commercial/live-data/README.md`](commercial/live-data/README.md) |
| Compare market channels and research case-study patterns | [`docs/market-comparables-and-case-studies.md`](docs/market-comparables-and-case-studies.md) · [`commercial/channel-map.csv`](commercial/channel-map.csv) |

---

## Categories at a glance

The portfolio is organised into **14 categories (divisions)**, each split into one or more **subjects (market segments)**. Category folders are under [`master/`](master/README.md); each category contains its subject folders, and each subject contains one folder per product.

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
| | **Total** | | **17 unique subjects** | **742** |

### Subjects (market segments)

Subjects are the second level of the folder tree. Some subjects span more than one category — for example **Construction and infrastructure** appears under Business technology, Digital products, Education, Engineering and Scientific intelligence.

| Subject | Items | Categories |
|---|---:|---|
| [Small business productivity](master/business-technology/small-business-productivity/README.md) | 113 | Business technology, Digital products |
| [Construction and infrastructure](master/business-technology/construction-and-infrastructure/README.md) | 74 | Business technology, Digital products, Education, Engineering, Scientific intelligence |
| [Creative audio](master/creative-technology/creative-audio/README.md) | 73 | Commerce, Creative technology, Engineering |
| [Scientific intelligence](master/scientific-intelligence/scientific-intelligence/README.md) | 68 | Scientific intelligence |
| [Engineering and physical products](master/engineering/engineering-and-physical-products/README.md) | 67 | Engineering |
| [Developer tools](master/software/developer-tools/README.md) | 65 | Digital products, Software |
| [Commerce and marketplaces](master/commerce/commerce-and-marketplaces/README.md) | 60 | Commerce |
| [Experimental research and strategic computing](master/research-and-development/experimental-research-and-strategic-computing/README.md) | 45 | Research and development |
| [Education](master/education/education/README.md) | 38 | Education |
| [Cybersecurity and digital infrastructure](master/infrastructure/cybersecurity-and-digital-infrastructure/README.md) | 37 | Infrastructure |
| [Sustainability and industrial efficiency](master/sustainability/sustainability-and-industrial-efficiency/README.md) | 32 | Business technology, Commerce, Engineering, Sustainability |
| [Financial administration and research](master/business-technology/financial-administration-and-research/README.md) | 24 | Business technology, Commerce, Software |
| [Professional administration](master/business-technology/professional-administration/README.md) | 14 | Business technology, Digital products |
| [Publications and intellectual property](master/digital-products/publications-and-intellectual-property/README.md) | 12 | Commerce, Creative technology, Digital products, Education, Intellectual property, Scientific intelligence |
| [AI and automation](master/artificial-intelligence/ai-and-automation/README.md) | 11 | Artificial intelligence |
| [Creative production](master/creative-technology/creative-production/README.md) | 6 | Creative technology |
| [Original games](master/gaming/original-games/README.md) | 3 | Gaming |

A full cross-index by category and subject is in [`master/README.md`](master/README.md).

---

## How the folder structure works

```text
passive-incomes/
├── README.md                  you are here
├── REPORT.md                  the public report
├── LICENSE                    MIT
├── CITATION.cff               citation metadata
├── master/                   master library: category → subject → product
│   ├── README.md              master index: all categories, subjects and counts
│   ├── <category>/
│   │   ├── README.md          category overview + every product in that division
│   │   └── <subject>/
│   │       ├── README.md      subject overview + product table + build tracker
│   │       ├── entries.csv    full data for this subject
│   │       └── <product-folder>/
│   │           └── README.md  product record, citation and build tracker
├── data/                      immutable source, append-only extensions, catalogue exports
├── docs/                      system architecture, methodology, market evidence, guides
├── products/                  permanent-ID artifact library and test evidence
├── registry/                  build register, status dashboard, build queue, asset audit
├── scripts/                   catalogue generator, product builders, integrity verifier
├── tests/                     regression tests
└── .github/                   issue form and portfolio validation CI
```

Each **product folder** is named `<op-id>-<product-slug>` (for example `op-001-timesheet-and-pay-tracker`) and contains one `README.md` (`master/<category>/<subject>/<product-folder>/README.md`). That record contains:

- a YAML front-matter block for machines (ID, slugs, prices, estimates, status, build fields);
- an **At a glance** table (price, billing model, development, launch, adoption, origin, status, readiness, first revenue route);
- **Market opportunity** (customers, scope, sector evidence, TAM/SAM/SOM status);
- **Commercial assessment** (pros, cons, competitive alternatives);
- **Validation and next action** (validation action, next action, release gate);
- **Provenance** (source entry, original discussion, trace resolution);
- a **Build tracker** (status, repository built, artifact URL, notes);
- a **Citation** block showing how to cite the catalogue — or the repository you built.

Store public build files in [`products/<OP-ID>/`](products/README.md), or cite their actual implementation repository/path in the register. The generated catalogue record stays separate.

---

## Launch phases (waves)

The portfolio sequences items into five commercial waves. The wave is recorded on each item (`launch_phase`) and used for ordering in the report.

| Wave | Meaning | Horizon (planning estimate) | Items |
|---|---|---|---:|
| W1 | Digital products | 1–14 days (editorial review excepted) | 184 |
| W2 | Paid services | Advertise in 1–7 days; deliver to agreed scope | 14 |
| W3 | Standalone software | 1–12 weeks | 287 |
| W4 | Scalable platforms | 1–12 months | 177 |
| W5 | Major ecosystems | 6 months to multi-year R&D | 80 |

## Recommended first ten

These are the ten items the source portfolio recommends sequencing first. They balance existing reusable assets, near-term paid services and standalone software. **None is asserted to be launched or ready.**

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

---

## Building from the list — and citing the repo that was built

Each catalogue item is designed to become **one sayable, buildable thing**. The intended loop is:

1. **Pick an item** (for example `OP-036`) from a subject folder.
2. **Read its record** — the market thesis, pros/cons, validation action, next action and release gate.
3. **Do the validation first.** The `Market validation action` and `Release gate / requirements` fields are the acceptance bar; do not skip them.
4. **Build it** under `products/<OP-ID>/` or in its appropriate existing repository; record the exact artifact/path.
5. **Register the build** in [`registry/built-products.csv`](registry/built-products.csv):
   `Build status`, `Repository URL`, `Artifact or app URL`, `Built by`, `Built at`, `Notes`.
6. **Re-run the generator** (`python3 scripts/build_catalog.py`) or open a *Register a built item* issue. The item page, its subject folder, the category folder and the combined CSV all pick up the repository link.
7. **Cite the build** in your README or product page:

   > Built from **Passive Incomes** catalogue item `OP-036` (Music project health checker).  
   > Catalogue: https://github.com/jayprophit/passive-incomes  
   > Implementation: `<your repository URL>`

Until an item is built, cite the catalogue record itself (every item page includes a ready-made citation). Once it is built, the item's `Repository built` field and the registry become the citation for anyone who wants to find or store the built thing digitally.

Build status vocabulary (see [`registry/README.md`](registry/README.md)):

`idea` → `spec` → `building` → `prototype` → `beta` → `built` → `released`, or `archived` / `blocked`.

The detailed how-to, including a definition of done and compliance reminders, is in [`docs/build-guide.md`](docs/build-guide.md).

### Register a built item

- Edit [`registry/built-products.csv`](registry/built-products.csv) and open a pull request, **or**
- Open an issue using the **[Register a built item](https://github.com/jayprophit/passive-incomes/issues/new?template=register-build.yml)** template.

---

## How this catalogue was produced

This repository was built by ingesting:

1. the ChatGPT conversation **“Monetising Existing Ideas”** — the full visible feed, including the original 88-opportunity catalogue, the expansion to additional areas, and the final ingestion pass; and
2. the two attached portfolio exports: `Commercial_Portfolio_Master.xlsx` (11 worksheets, v1) and `Commercial_Portfolio_All_Entries.csv` (921 rows, 35 columns).

The CSV is reproduced unmodified in [`data/source/`](data/source/). The 921 source rows reconcile as:

| Record type | Rows | Meaning |
|---|---:|---|
| Opportunity / component | 742 | The catalogue items, `OP-001`–`OP-742` |
| Field / format | 41 | Delivery formats and channels (taxonomy) |
| Repository / business | 33 | Repository and business lineage records |
| Revenue method | 30 | Revenue models and billing channels |
| Process stage | 24 | Execution roadmap stages |
| Additional mention / alias | 20 | Mentions that map to an existing opportunity ID |
| Asset class | 17 | Portfolio asset inventory |
| Division | 14 | The 14 commercial divisions |
| **Total** | **921** | |

Of the 742 opportunity rows, trace resolution is: 567 new granular opportunities from detailed feed ingestion and 175 preserved original rows (567 + 175 = 742). The 159 taxonomy/strategy rows are not separate SKUs, and the 20 alias rows resolve to existing opportunity IDs.

Full detail, including column definitions and known limitations, is in [`docs/methodology.md`](docs/methodology.md) and [`docs/data-dictionary.md`](docs/data-dictionary.md).

### Regenerating the catalogue

```bash
python3 scripts/build_catalog.py
```

This reads the immutable `data/source/Commercial_Portfolio_All_Entries.csv`, optional append-only `data/extensions/*.csv`, and `registry/built-products.csv` and updates generated files in `master/` without deleting other files, plus `data/passive-incomes-catalog.csv`, `data/divisions.csv` and `data/subjects.csv` and `registry/BUILD_STATUS.md`. Only the Python standard library is needed. Verify the results with `python3 scripts/verify_portfolio.py` and `python3 -m unittest discover -s tests -v`. Do not edit generated catalogue files by hand for build tracking — edit the registry and regenerate.

---

## Scope, caveats and responsible use

- **No item is launched, ready or validated.** The 24 `Audit required` items are existing assets or repository capabilities that still need auditing. Everything else is `Not started`.
- **Prices and times are estimates.** Price ranges, development times, launch times and adoption horizons are planning estimates from the source portfolio, not quotes or forecasts.
- **Market research is a hypothesis set.** Every item has `Market sizing input status: Missing assumptions`; TAM/SAM/SOM are intentionally blank. The 16 sector indicators in [`docs/market-evidence.md`](docs/market-evidence.md) are broad context from public sources, are not product TAMs and must not be summed.
- **No market capitalisation is invented.** Market cap is `N/A — no listed equity` throughout; these are private concepts.
- **Some items are regulated or safety-sensitive.** Financial tools must avoid live trading/investment execution until qualified and compliant. Health-adjacent tools must stay non-diagnostic. Construction/rail tools must not be presented as qualified safety-critical systems. AI, security and data products need privacy, licensing and security review. The `Release gate / requirements` field names the bar for each item.
- **Rights and provenance matter.** Check that you own or can license the underlying material before selling it. The `Origin / canonical owner`, `Provenance` and `Readiness / evidence` fields are starting points, not legal clearance.
- **Source evidence is dated as of 28 December 2026.** Verify any figure or link before relying on it.
- **No warranty.** This is a planning and organisational resource, not financial, legal, tax or professional advice.

---

## License

[MIT](LICENSE) © 2026 Jonathan Powell. You are free to use, copy, modify, build on and distribute this catalogue (including commercially) with attribution, and **without warranty**. If you build an item, please link your repository in the register so others can find it.

## Citation

See [`CITATION.cff`](CITATION.cff). Plain-text form:

> Powell, Jonathan. *Passive Incomes: public report and buildable catalogue of 835 income-generating opportunities* (v3.1.0, 2026). https://github.com/jayprophit/passive-incomes

## Acknowledgements and provenance

Derived from the source portfolio conversation “Monetising Existing Ideas” and the attached `Commercial_Portfolio_Master.xlsx` / `Commercial_Portfolio_All_Entries.csv`. The public-sector indicators in [`docs/market-evidence.md`](docs/market-evidence.md) are sourced to DBT, ONS, DSIT, DCMS, DfE and Ukie as recorded in the workbook.


## Cross-platform and complete product builds

- [Product platform and stack matrix](registry/platform-stack-matrix.csv) — all opportunity IDs, planned delivery profiles, multiple distribution choices and explicit evidence status.
- [Cross-platform/full-stack completion standard](quality/platform-support/README.md) — target groups, applicable stack layers and qualification gates.
- [Creative asset and engineering product range](quality/platform-support/creative-asset-range.md) — CAD models, designs, blueprints, schematics, game assets, imagery, video, audio, sound banks and plugins; candidate choices, not manufactured or released assets.
