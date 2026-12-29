# Gap analysis — what is built, what is missing, and what remains

**As of:** 29 December 2026 · **Data:** `registry/built-products.csv`, `data/passive-incomes-catalog.csv`, `data/build-coverage-*.csv`, `registry/BUILD_STATUS.md`

This page answers four questions directly:

1. **Has every product from the spreadsheet been built?** No.
2. **Have alternatives been built?** No alternative implementations have been built in this repository; external alternatives are named on every item.
3. **What is missing across categories, subjects, products and assets?** A quantified gap follows.
4. **What is present in the repository?** The complete 795-product catalogue, 90 prototypes (including 37 from the original 742 and all 53 appended opportunities), 2 canonical asset specifications and 0 commercial releases.

---

## 1. The headline numbers

| Measure | Count | Share |
|---|---:|---:|
| Products in live catalogue | **795** | 100% |
| — original 742 baseline | 742 | — |
| — appended opportunities (OP-743–OP-795) | 53 | — |
| Registered as `idea` | **703** | 88.43% |
| Registered as `spec` (canonical asset linked, not built here) | **2** | 0.25% |
| Working `prototype` records | **90** | 11.32% |
| `beta` / `built` / `released` | **0 / 0 / 0** | 0% |
| Implementation coverage (prototype or better) | **90 / 795** | **11.32%** |
| Commercial-release coverage | **0 / 795** | **0%** |
| Original 742: prototypes / ideas / specs | **37 / 703 / 2** | 4.99% prototype |
| Appended 53 (OP-743–OP-795): prototypes | **53 / 53** | 100% prototype |
| Source items marked `Audit required` | **24** | 3.02% of 795 |
| Categories with at least one prototype | **10 / 14** | 71.4% |
| Subjects with at least one prototype | **13 / 17** | 76.5% |

**Note on the numbers:** the catalogue has grown from the original 742-row spreadsheet to 795 live products through an append-only intake (25 investment/property/entrepreneurship + 28 creator/online-business opportunities). All 53 appended opportunities have local prototype packages from the concurrent build batches. The original 742 baseline has **37 prototypes, 2 specs and 703 ideas**.

**Prototype batches:** Batch 001–002 workbooks and bundles; Batch 003 (OP-743–767) investment/property/business packages; Batch 004 (OP-017 etc.) design packages; Batch 005 (OP-768–795) creator/online-business packages; Batch 006 quality/delivery editions; **Batch 007** (this update) adds 8 further prototypes: OP-043 and OP-045 full-stack cross-platform apps; OP-052 WebAudio plugin pack; OP-100 game asset pack; OP-142 motion templates; OP-251 CAD/STL/DXF design bundle; OP-270 SVG icons/stock image pack; OP-438 synthesized sample library.

---

## 2. Coverage by category

| Category | Products | Prototypes | Coverage | Ideas | Specs |
|---|---:|---:|---:|---:|---:|
| Digital products | 77 | 23 | 29.87% | 54 | 0 |
| Business technology | 193 | 43 | 22.28% | 150 | 0 |
| Software | 69 | 8 | 11.59% | 61 | 0 |
| Artificial intelligence | 11 | 1 | 9.09% | 10 | 0 |
| Education | 41 | 3 | 7.32% | 38 | 0 |
| Engineering | 74 | 4 | 5.41% | 70 | 0 |
| Creative technology | 76 | 4 | 5.26% | 71 | 1 |
| Commerce | 68 | 2 | 2.94% | 66 | 0 |
| Gaming | 3 | 1 | 33.33% | 2 | 0 |
| Intellectual property | 2 | 1 | 50.0% | 1 | 0 |
| Infrastructure | 37 | 0 | 0% | 37 | 0 |
| Research and development | 45 | 0 | 0% | 45 | 0 |
| Scientific intelligence | 70 | 0 | 0% | 69 | 1 |
| Sustainability | 29 | 0 | 0% | 29 | 0 |

**4 of 14 categories have zero prototypes:** Infrastructure, Research and development, Scientific intelligence and Sustainability. The two canonical specs are OP-005 (MAT book, Scientific intelligence) and OP-009 (Poietek audio, Creative technology) — linked to exact external revisions, not built or audited here.

**What is missing by category:** Software has 61 ideas despite 8 prototypes; Infrastructure has no cloud/security/identity build; Scientific intelligence has no local prototype (MAT is an external spec only); Sustainability has 29 ideas and no build; Commerce, Education, Engineering and Creative technology remain mostly ideas. Many 742-baseline products are components/variants rather than standalone SKUs.

Machine-readable: [`data/build-coverage-by-category.csv`](../data/build-coverage-by-category.csv).

---

## 3. Coverage by subject

| Subject | Products | Prototypes | Coverage |
|---|---:|---:|---:|
| Creative production | 11 | 7 | 63.64% |
| Financial administration and research | 40 | 21 | 52.50% |
| Original games | 3 | 1 | 33.33% |
| Professional administration | 21 | 7 | 33.33% |
| Small business productivity | 130 | 22 | 16.92% |
| Developer tools | 69 | 9 | 13.04% |
| Construction and infrastructure | 74 | 7 | 9.46% |
| AI and automation | 11 | 1 | 9.09% |
| Education | 39 | 3 | 7.69% |
| Engineering and physical products | 67 | 4 | 5.97% |
| Creative audio | 74 | 3 | 4.05% |
| Commerce and marketplaces | 62 | 2 | 3.23% |
| Publications and intellectual property | 12 | 3 | 25.0% |
| Cybersecurity and digital infrastructure | 37 | 0 | 0% |
| Experimental research and strategic computing | 45 | 0 | 0% |
| Scientific intelligence | 68 | 0 | 0% |
| Sustainability and industrial efficiency | 32 | 0 | 0% |

**4 of 17 subjects have zero prototypes:** Cybersecurity and digital infrastructure, Experimental research and strategic computing, Scientific intelligence, and Sustainability and industrial efficiency.

Machine-readable: [`data/build-coverage-by-subject.csv`](../data/build-coverage-by-subject.csv).

---

## 4. Coverage by launch wave

| Wave | Meaning | Products | Prototypes | Coverage |
|---|---|---:|---:|---:|
| W1 | Digital products | 233 | 81 | 34.76% |
| W2 | Paid services | 14 | 0 | 0% |
| W3 | Standalone software | 291 | 9 | 3.09% |
| W4 | Scalable platforms | 177 | 0 | 0% |
| W5 | Major ecosystems | 80 | 0 | 0% |

**W2, W4 and W5 are entirely unbuilt.** W3 has 9 prototypes (including the Batch 007 full-stack apps and plugin/motion prototypes); W1 carries most packaged artifacts. Services, scalable platforms and ecosystems remain proposals.

Machine-readable: [`data/build-coverage-by-wave.csv`](../data/build-coverage-by-wave.csv).

---

## 5. Have alternatives been built?

**No alternative implementations have been contributed by this repository.** The artifacts are original generated templates, apps and assets. The catalogue records **competitive alternatives** for every product; these are external incumbents a buyer could use instead, not our products or endorsements.

| Competitive alternative cluster (source wording) | Products describing it |
|---|---:|
| Spreadsheets, invoicing and CRM incumbents | 113 |
| Generic spreadsheets and construction software | 74 |
| Sample libraries, DAWs and specialist plugins | 73 |
| Textbooks, materials databases and open reference sources | 68 |
| Open designs, industrial vendors and engineering tools | 67 |
| Open-source toolchains and developer SaaS | 65 |
| Established marketplaces and independent website platforms | 60 |
| Established research institutions, tool vendors and open research | 45 |
| Free learning platforms and educational publishers | 38 |
| Security platforms, open-source tools and managed providers | 37 |
| Consultants, resource audits and sustainability software | 32 |
| Template libraries, creator platforms, SaaS and open-source tools (specific competitors not researched) | 28 |
| Spreadsheets, specialist research tools, administrative software and professional services (specific competitors not researched) | 25 |
| Accounting products, spreadsheets and analytics platforms | 24 |
| Vertical administration software and manual office processes | 14 |
| Free reference sources and established publishing catalogues | 12 |
| Established AI assistants, automation suites and open source | 11 |
| Asset marketplaces and editing suites | 6 |
| Independent games and game asset stores | 3 |

**Implication:** every family is crowded. The wedge must be a narrower buyer, a specific workflow, easier onboarding, lower price for that job, trust/education and distribution where the buyer already searches. See [`docs/monetisation-and-adoption.md`](monetisation-and-adoption.md) and the existing [`commercial/README.md`](../commercial/README.md).

---

## 6. What is missing beyond product builds

### Data and evidence
- **Market sizing:** `Missing assumptions` for 795/795 live products; TAM/SAM/SOM blank.
- **Price gaps:** **155/795** products have no numeric price.
- **Customer validation:** no recorded customer interviews, paid pilots or sales across the portfolio.
- **Native testing:** not all artifacts have native-platform/recalculation qualification; full-stack browser/HTTP routes, CAD/slicer/audio/DAW/game-engine/WebAudio manual tests remain outstanding.
- **Analytics:** no download, waitlist, conversion, refund or sales data.

### Existing assets
- **24 `Audit required` baseline items**; 20 have candidate canonical repository URLs; OP-005 (MAT) and OP-009 (Poietek) are linked as specs with AGPL-3.0/provenance/rights obligations still to resolve.
- No rights/licence clearance is complete for absorbed or legacy assets.
- Audit queue: [`registry/asset-audit-queue.csv`](../registry/asset-audit-queue.csv) · audit details: [`docs/batch-004-asset-audit.md`](batch-004-asset-audit.md).

### Commerce and launch
- No landing pages, pricing pages, live checkout links, refund/licence-support workflow or real sales evidence.
- No brand/screenshots/demo videos/testimonials/case studies.
- No tax/VAT/merchant configuration.
- **0 commercial releases.**

### Product and operations
- No beta users, support/issue process, changelog/roadmap per product, privacy terms, accessibility audit or SLA.
- No native app-store builds; no native VST/AU/AAX plugin; no encoded MP4/WebM video (animated SVG/HTML templates supplied).
- No customer data hosting/hardening: full-stack apps are local-first prototypes without authentication/TLS.
- No automated browser/E2E tests for full-stack apps; DB-layer tests exist (2 per app).

### Coverage gaps by feasibility
| Feasibility | What remains | Approach |
|---|---|---|
| Quick W1 digital packages | Remaining W1 ideas; most 703 ideas are W1–W5 components | Build only tightly bundled, validated products; preserve permanent IDs |
| W2 services (14) | No service pages/packages/case studies | Sell fixed-scope services first for cash and insight |
| W3 software (282 unbuilt) | Micro-SaaS/apps/plugins need engineering, security, support | Convert one validated manual workflow into hosted app |
| W4/W5 (257 unbuilt) | Platforms/ecosystems need team, capital, R&D | Partner/fund; keep as roadmap |
| Rights-heavy (MAT, Poietek, creative) | Canonical specs external; licence/accuracy audit | Resolve AGPL/rights/accuracy before building or distributing |

---

## 7. What would “building everything” require?

Literal 795/795 coverage is not a sensible near-term target: many entries are components or variants of one product family, and all 90 prototypes still need customer/compliance qualification.

| Stage | Target | Approach | Gates |
|---|---|---|---|
| Now | 795 catalogued · 90 prototypes · 2 specs (done) | Batch 001–007 original packages and linked canonical assets | Native/recalculation, browser tests, rights, checkout, support |
| Next 30 days | 2–4 qualified bundles, first service offer | Package related IDs (Finance, Contractor, AI toolkit, Creative/game kit); 10 customer interviews; fixed-scope service | Native platform tests, sample delivery, price test |
| 90 days | 1–3 qualified releases | Checkout/delivery/refund/licence/support, demand evidence | Real payment and customer acceptance; no premature release claim |
| 3–12 months | Selected W3 micro-SaaS | Turn validated workflow into hosted app with auth/TLS/backups | Security, retention, support, subscription economics |
| 12+ months | Selected W4/W5 platforms | Partner/fund; treat as R&D | Product-market fit, team, capital, compliance |

The bottleneck is **not** generating more files; it is validation, distribution and trust. See [`docs/monetisation-and-adoption.md`](monetisation-and-adoption.md) and [`commercial/README.md`](../commercial/README.md).

---

## 8. What the repository already has

- ✅ Complete 795-product catalogue in `master/` (14 categories, 36 category × subject folders, 795 product folders) and machine-readable data.
- ✅ Product library `products/` with **90 prototypes** (workbooks, bundles, ZIP packages, full-stack apps, CAD/design/audio/motion assets) plus 2 canonical specs linked at exact revisions.
- ✅ Build register `registry/built-products.csv` (795 rows), live dashboard `registry/BUILD_STATUS.md`, build queue `registry/BUILD_QUEUE.md`, product-quality register, existing-asset audit queue and commercial offer registers.
- ✅ Evidence manifests across batches; Batch 007 manifest: [`batch-007-manifest.json`](../products/evidence/batch-007-manifest.json).
- ✅ Generators/tests: `scripts/build_catalog.py`, `scripts/build_coverage.py`, `scripts/build_creative_assets.py`, `scripts/verify_portfolio.py`, `scripts/audit_product_quality.py`, full-stack DB tests and catalogue safety tests.
- ✅ Public report, README, MIT licence, citation, methodology, data dictionary, build guide, architecture, quality standard, commercial roadmap, platform compatibility, full-stack architecture and `design-library/` (templates, blueprints, schematics, designs, multiple-choice matrices).

**Summary:** 90 of 795 product records have a prototype (11.32%); 37 of the original 742 baseline (4.99%); all 53 appended opportunities have prototypes; **0 are commercially released**. The catalogue and starter product library are substantial; the next value comes from platform qualification, customer validation, packaging and distribution — not from blindly building the remaining 705 unbuilt records.
