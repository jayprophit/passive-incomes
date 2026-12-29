# Gap analysis — what is built, what is missing, and what remains

**As of:** 29 December 2026 · **Data:** `registry/built-products.csv`, `data/passive-incomes-catalog.csv`, `data/build-coverage-*.csv`, `registry/BUILD_STATUS.md`

## 1. Headline numbers

| Measure | Count | Share |
|---|---:|---:|
| Products in live catalogue | **835** | 100% |
| — original 742 baseline | 742 | — |
| — appended opportunities (OP-743–OP-835) | 93 | — |
| Registered as `idea` | **695** | 83.23% |
| Registered as `spec` (external canonical asset linked) | **2** | 0.25% |
| Working `prototype` records | **138** | **16.53%** |
| `beta` / `built` / `released` | **0 / 0 / 0** | 0% |
| Implementation coverage (prototype or better) | **138 / 835** | **16.53%** |
| Commercial-release coverage | **0 / 835** | **0%** |
| Original 742: prototypes / ideas / specs | **45 / 695 / 2** | 6.06% prototype |
| Appended 93: prototypes | **93 / 93** | 100% prototype |
| Categories with ≥1 prototype | **14 / 14** | 100% |
| Subjects with ≥1 prototype | **19 / 19** | 100% |

**Has every product been built? No.** 138 of 835 product records have prototype artifacts; 695 are ideas and 2 are external canonical specifications; 0 are commercially released. Of the original 742 spreadsheet baseline, 45 are prototypes (6.06%). All 93 appended opportunities (OP-743–OP-835) have prototypes.

**Has alternatives been built?** No alternative implementations have been built by this repository. Every opportunity records external competitive alternatives in the catalogue.

**Batch 011 additions (8 existing opportunities; zero-coverage closure):** OP-054 and OP-124 (Sustainability), OP-034 and OP-055 (Scientific intelligence), OP-048 and OP-136 (Infrastructure / cybersecurity & digital infrastructure), OP-085 and OP-088 (Research and development / experimental research & strategic computing). All 14 categories and 19 subjects now have ≥1 prototype. Templates/contracts/calculators only; scientific, engineering, safety, financial, legal and customer review outstanding.

**Batch 010 additions (8 new appended opportunities OP-828–OP-835):** crypto/fiat portfolio ledger app, DeFi compounding scenario calculator, staking tracker, NFT launch/provenance pack, mining energy calculator, paper-only trading/backtest log, smart-contract audit checklist and CeFi/DeFi comparison pack. All prototypes; financial/legal/tax review and customer gates open; **not financial advice**.

**Batch 009 additions (12 new appended opportunities OP-816–OP-827):** validation sprint tracker app, commercial readiness scoring pack, AI data licensing readiness, dataset API starter, DePIN operations pack, automation marketplace starter, voice/activity rights pack, localisation phrase pack, agent experiment log, build-once playbook, short-form hooks pack and audiobook/narration release pack. All prototypes; legal/privacy/security and customer gates open; not legal or financial advice.

**Batch 008 additions (20 new appended opportunities OP-796–OP-815):** OP-796–OP-802 contract/policy starter packs; OP-803/OP-804 full-stack booking and expense apps; OP-805–OP-807 construction stock/social/UI visual packs; OP-808/OP-809 audio packs; OP-810 short-form video templates; OP-811–OP-815 product launch, SOP, website wireframe, site inspection and client onboarding blueprint packs. All are **prototypes**, not commercial releases; contract packs are **not legal advice**.

**Engineering knowledge:** `engineering-knowledge/` records 13 sources, 25 building blocks, 25 requirements, 12 gaps and 10 work packages; see [progress report](../engineering-knowledge/reports/progress.md).

---

## 2. Coverage by category

| Category | Products | Prototypes | Coverage | Ideas | Specs |
|---|---:|---:|---:|---:|---:|
| Business technology | 204 | 54 | 26.47% | 150 | 0 |
| Creative technology | 81 | 9 | 11.11% | 71 | 1 |
| Digital products | 80 | 26 | 32.5% | 54 | 0 |
| Engineering | 74 | 4 | 5.41% | 70 | 0 |
| Scientific intelligence | 70 | 0 | 0.0% | 69 | 1 |
| Software | 70 | 9 | 12.86% | 61 | 0 |
| Commerce | 68 | 2 | 2.94% | 66 | 0 |
| Research and development | 45 | 0 | 0.0% | 45 | 0 |
| Education | 41 | 3 | 7.32% | 38 | 0 |
| Infrastructure | 37 | 0 | 0.0% | 37 | 0 |
| Sustainability | 29 | 0 | 0.0% | 29 | 0 |
| Artificial intelligence | 11 | 1 | 9.09% | 10 | 0 |
| Gaming | 3 | 1 | 33.33% | 2 | 0 |
| Intellectual property | 2 | 1 | 50.0% | 1 | 0 |

**Categories with zero prototypes:** Infrastructure, Research and development, Scientific intelligence, Sustainability.

---

## 3. Coverage by subject

| Subject | Products | Prototypes | Coverage |
|---|---:|---:|---:|
| Small business productivity | 134 | 26 | 19.4% |
| Construction and infrastructure | 76 | 9 | 11.84% |
| Creative audio | 76 | 5 | 6.58% |
| Developer tools | 70 | 10 | 14.29% |
| Scientific intelligence | 68 | 0 | 0.0% |
| Engineering and physical products | 67 | 4 | 5.97% |
| Commerce and marketplaces | 62 | 2 | 3.23% |
| Experimental research and strategic computing | 45 | 0 | 0.0% |
| Financial administration and research | 41 | 22 | 53.66% |
| Education | 39 | 3 | 7.69% |
| Cybersecurity and digital infrastructure | 37 | 0 | 0.0% |
| Sustainability and industrial efficiency | 32 | 0 | 0.0% |
| Professional administration | 28 | 14 | 50.0% |
| Creative production | 14 | 10 | 71.43% |
| Publications and intellectual property | 12 | 3 | 25.0% |
| AI and automation | 11 | 1 | 9.09% |
| Original games | 3 | 1 | 33.33% |

**Subjects with zero prototypes:** Cybersecurity and digital infrastructure, Experimental research and strategic computing, Scientific intelligence, Sustainability and industrial efficiency.

---

## 4. Coverage by launch wave

| Wave | Products | Prototypes | Coverage |
|---|---:|---:|---:|
| W1 | 251 | 99 | 39.44% |
| W2 | 14 | 0 | 0.0% |
| W3 | 293 | 11 | 3.75% |
| W4 | 177 | 0 | 0.0% |
| W5 | 80 | 0 | 0.0% |

W2 paid services, W4 scalable platforms and W5 ecosystems remain entirely unbuilt. W1 carries most productized artifacts; W3 includes full-stack apps, WebAudio, CAD/design and motion/blueprint prototypes.

---

## 5. What is missing beyond products

- **Validation:** no recorded customer interviews, paid pilots or sales; no independent human verification records for built/released states.
- **Platform qualification:** browser/HTTP/E2E tests for full-stack apps; native Excel/LibreOffice/Google Sheets/Numbers compatibility for workbooks; CAD/slicer/printer, audio/DAW, game-engine and browser rendering tests for creative packs remain outstanding.
- **Security/hosting:** full-stack apps have no authentication/TLS yet; keep localhost/trusted LAN only until hardened.
- **Video:** no encoded MP4/WebM (no video encoder in this environment); HTML/CSS/SVG motion templates and storyboards supplied.
- **Legal:** contract/policy starter templates require qualified jurisdiction-specific review; not legal advice.
- **Existing assets:** 24 baseline `Audit required` items; OP-005 and OP-009 are linked specs with AGPL-3.0/provenance obligations to resolve; no rights audit complete.
- **Data:** market sizing `Missing assumptions` for 835/835; 155 baseline items have no numeric price.
- **Commerce:** no landing pages/checkout/refund/licence/support workflow or real sales evidence.

---

## 6. What would closing the gap require

| Stage | Target | Main gates |
|---|---|---|
| Now | 835 catalogued, 138 prototypes, 2 specs | Platform/browser testing, human review, rights, checkout, support |
| Next 30 days | 2–4 qualified bundles + one service offer | 5–10 customer interviews per family; native/browser tests; sample delivery |
| 90 days | 1–3 qualified releases | Real checkout, refund/licence/support, customer acceptance |
| 3–12 months | Selected W3 micro-SaaS | Auth/TLS, backups, retention, support economics |
| 12+ months | Selected W4/W5 platforms | Partner/fund, team, compliance |

See [monetisation & mass adoption](monetisation-and-adoption.md), [platform compatibility](platform-compatibility.md), [full-stack architecture](fullstack-architecture.md), [engineering knowledge](../engineering-knowledge/README.md) and the existing [commercial roadmap](../commercial/README.md).
