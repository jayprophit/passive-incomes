# Validation system

Evidence-first process for testing catalogue opportunities before building or promoting them. Companion machine-readable trackers:

- [`data/commercial-validation-tracker.csv`](../../data/commercial-validation-tracker.csv) — one row per opportunity (835 at v2.0.0)
- [`data/commercial-readiness-tracker.xlsx`](../../data/commercial-readiness-tracker.xlsx) — spreadsheet with scoring formulas, evidence log and decision rules
- Rules: [`validation-rules.json`](validation-rules.json)

**Important:** columns for conversations, pre-orders, LOIs, sales and revenue are deliberately empty/zero until real evidence exists. Never fabricate results, quotes, tests or customers. Scores are heuristics, not proof.

## 14-day paper/paid validation sprint

1. **Day 0 — Choose one opportunity.** Use the readiness template to name buyer, pain, price and the cheapest test.
2. **Day 1–3 — 10–20 outreach messages.** Use `templates/outreach.md`; record every reply in the evidence log.
3. **Day 3–5 — 5–10 conversations.** Use `templates/interview-notes.md`; ask about current spend and past behaviour, not hypotheticals.
4. **Day 5–8 — Offer evidence.** A landing page, pre-order/deposit, LOI or paid pilot. Do not promise capabilities the prototype lacks.
5. **Day 8–12 — Deliver/support test.** Record actual time, costs and objections.
6. **Day 13–14 — Decide:** continue, fix, or kill using `templates/decision-record.md` and the rules JSON.

## Decision rules (defaults — adjust explicitly)

- **Build/continue:** ≥1 real paid commitment (deposit/pre-order/sale) OR a signed LOI plus repeated willingness-to-pay evidence, and compliance path is plausible.
- **Fix/park:** positive conversations but no paid commitment, or unresolved delivery/compliance blocker.
- **Kill:** 15+ genuine buyer conversations with no paid signal, price below delivery cost, or legal/ethical blocker.
- **Never promote to `released`** without real customer evidence, support and delivery checks, and the relevant legal/compliance review.

## Evidence discipline

- Store raw dates, source links, names only with consent, and amounts exactly as occurred.
- Separate **stated interest**, **pre-order/deposit**, **LOI** and **paid sale**.
- No fake scarcity, fake testimonials, fake market caps or invented sales.

**Not legal, tax or financial advice.** For regulated products (finance/crypto/health/legal), get qualified review before any external offer.
