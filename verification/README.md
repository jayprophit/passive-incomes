# Verification of research, platform data and claims

**Status:** verification is **not complete**. No platform payout term, regulator rule, code audit, scientific claim or financial return in the repository is independently verified just because it is documented.

This folder separates:
1. `claims-register.csv` — claim, evidence status, required source/check and owner.
2. `creator-platform-source-register.csv` — 98 creator platforms seeded from `data/reference/creator-platforms.csv`, all marked pending primary-source verification.
3. `blockchain-model-source-register.csv` — 23 blockchain/crypto/fiat models pending primary-source/legal verification.
4. `source-register.csv` — authoritative source locations and verification method to fill.
5. `verification-report.json` — generated offline structural check by `scripts/verify_research_claims.py` (checks completeness/status vocabulary only; no network browsing).

## Minimum verification procedure
1. Open the primary source (official platform terms/pricing/help page, regulator, standard body or primary research paper).
2. Save URL, retrieval date, page title, key exact quote and archive/screenshot reference in private or repo evidence with permission.
3. Update status to `verified_with_primary_source` only with a named verifier and date; otherwise keep `pending` / `unverified`.
4. Record contradictory evidence; never silently overwrite.
5. Re-verify time-sensitive fees/terms before pricing, launch or investment/legal decisions.

**Research claims are hypotheses unless primary evidence is attached.** Do not use this repo as financial, legal or medical advice.
