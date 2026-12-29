# Market comparables and case studies

**Source note:** consolidated from the DeepSeek research conversation “Passive incomes repo overview” (read 2026-12-29) and the repo’s existing gap/monetisation analyses. Figures are **secondary estimates** reported in that research chat and are not audited or independently verified here. Verify every fee, rating and case study claim against primary sources before using it in a listing or business decision.

## 1. Model comparison: open vs closed vs curated catalogue

| Dimension | Open-source self-hosted (e.g. WordPress/self-hosted tools) | Closed SaaS / marketplace | Curated repo catalogue + prototypes |
|---|---|---|---|
| Up-front build effort | Medium–high | High | Medium–high |
| Ongoing cost | Hosting/domain/support | Hosting + support + fees | Hosting + support |
| Control/moat | Code and data mostly yours; distribution is the hard part | Platform owns billing/discovery; terms can change | Owned catalogue, reusable evidence, cross-platform code |
| Distribution | You bring traffic/community | Marketplace may bring traffic | You bring traffic; or use creator channels |
| Main risks | Maintenance/security/support burden | Fee increases, banning, API/policy changes, competition | Over-building unvalidated ideas; support burden; fake-income hype |
| Better when | Niche developers/value local control | Buyer search intent already exists | One repeatable build system and honest validation pipeline |

The repo’s choice: **open standards + Python/JS/SQLite + own validation evidence**, while keeping marketplace options open as distribution channels (see `docs/monetisation-and-adoption.md`).

## 2. Channel economics (secondary summary — verify current fees)

| Channel | Reported model (verify) | Implication |
|---|---|---|
| Gumroad | Research summary reported ~10% + $0.50 per sale (plus payment/tax handling); plans/fees change | Easy storefront, but low ticket prices suffer; use own checkout or higher-priced bundles |
| Payhip | Research summary reported 5% free plan → 0% on paid plan | Lower long-run fees if volume justifies subscription |
| WordPress plugin marketplace | Research summary reported ~70/30 renewals on marketplace (vs ~100% direct) and renewal-based income | Renewal model can be strong; support/updates required |
| CodeCanyon | Research summary reported exclusive-author rate ~55% rising to ~70% with volume | Distribution valuable for code; licensing/support terms constrain |
| Etsy | Listing/transaction fees + payment processing; handmade/digital buyer intent | Strong search for templates/printables; crowded; disclosure and IP rules |
| Shopify App Store | Research summary reported 0%/15% revenue share depending on plan (verify) | App distribution, but review/support/security burden |
| Spotify audiobooks / Audible | Research summary mentioned distribution/royalty splits (30–70% range) | Rights and narration/quality matter; check current distributor terms |
| Bandcamp | Research summary reported ~10–15% artist-share range (verify) | Direct fan relationship for music; payment terms change |

## 3. Case-study patterns (not fabricated results)

The DeepSeek conversation referenced examples such as a code-script marketplace listing, a Shopify app, a WordPress plugin, digital templates and an ebook. Treat these as **patterns to investigate**, not verified case studies until primary sources are saved in `evidence/`:

| Pattern | Common reported success factors | Common failures |
|---|---|---|
| Code script / template on marketplace | Clear niche, demo, docs, low support load | Hardcoded secrets, poor docs, support floods, licence conflicts |
| Micro-SaaS (e.g. Shopify/WordPress-adjacent) | Recurring pain, onboarding, reliable billing | High support/security costs, churn, platform dependency |
| Digital templates / spreadsheets | Search keywords, fast delivery, licence clarity | Generic competition, low price, easy imitation, refunds |
| Ebook / guide | Mindshare/audience, clear promise, editing | Writing without distribution, misleading claims, poor quality |
| Paid plugin/app with renewals | Renewals fund updates; clear value | Abandonware, breaking updates, support burnout |

### Cold-start failure lessons
- **Distribution is the product risk.** Building gets easier with AI; getting buyer attention does not.
- **Support and trust are the moat.** Fast fixes, clear docs, honest limits and refunds.
- **Marketplace dependency is systemic.** Use marketplaces for discovery; bring buyers to owned email/store where allowed.
- **Do not fake traction.** Fake reviews/sales/testimonials are unethical, breach platform rules and often illegal.
- **Validate before building.** A 14-day validation tracker and cheap evidence beats another unvalidated prototype.

## 4. Review feedback pattern (research summary)

| Positive themes | Negative themes | Repo response |
|---|---|---|
| Clear architecture, honest limits, cross-platform | "Too much generated documentation / inflated claims" | Keep prototype vs released strict; label structural checks as structural; add evidence pipeline |
| Comprehensive catalogue and traceability | Not enough live data / outdated opportunity claims | Add `commercial/live-data/` scaffold + validation trackers |
| Useful full-stack PWA pattern | Auth/billing/support missing | Explicit release gates; no `released` status without hardening |
| Good monetisation ideas | Too many ideas, not enough execution | 14-day sprint rules + readiness scores + kill rules |
| Creator/blockchain breadth | Crypto hype/risk | Explicit centralised/decentralised risk disclosures and no yield promises |

## 5. Persona comparison (solo creator / small team)

| Approach | Build time | Cost | Control | Main trade-offs |
|---|---|---|---|---|
| Manual templates/assets | Days | Low | High | Hard to scale; human time |
| WordPress/plugin or micro-SaaS | Weeks–months | Hosting/support | Medium–high | Maintenance/security/support; recurring revenue possible |
| AI-assisted full-stack prototype (this repo) | Hours–days | Low initially | Medium–high | Needs human review, auth/TLS/billing hardening, real user validation |

## 6. Related repo documents
- [`docs/gap-analysis.md`](gap-analysis.md)
- [`docs/monetisation-and-adoption.md`](monetisation-and-adoption.md)
- [`docs/creator-platforms-and-monetisation.md`](creator-platforms-and-monetisation.md)
- [`docs/blockchain-crypto-fiat-monetisation.md`](blockchain-crypto-fiat-monetisation.md)
- [`commercial/channel-map.csv`](../commercial/channel-map.csv)
