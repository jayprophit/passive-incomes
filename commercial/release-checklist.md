# Commercial release evidence checklist

Copy into an approved private or appropriately redacted product evidence record. A filled template is not itself evidence. Do not include customer PII, payment data, secrets, protected source or proprietary material in the public repository. No release without the applicable gates and explicit launch authority.

| Field | Required evidence |
|---|---|
| Candidate / opportunity IDs | Commercial offer ID and all corresponding permanent OP IDs |
| Technical source | Canonical repository, path, exact revision, artifact/version/hash, bundle components |
| Offer scope | What buyer receives, free edition disclosure, supported device/software and known limitations |
| Packaging | Actual output files, clean install/open/demo with synthetic data, instructions and version |
| Content and code refinement | [Quality record](../quality/README.md) for every component, material claim and exact artifact/revision; human-readable copy, substantiation, real functionality and separate verification evidence |
| Technical qualification | Reproduction of item-specific functional, security, privacy, rights, accessibility and compatibility checks; record failed/untested cases |
| Rights | Exact licence, rights ownership, original materials, third-party provenance; preserve already-granted licences |
| Market validation | Actual consented buyer feedback, objections and willingness-to-pay observations; no invented demand |
| Channel | Approved provider and listing status, current terms/fees, currency/tax and refund rules |
| Payment/fulfilment | Legitimate test-mode receipt, delivery/access and refund/support check; no fake orders or live card data |
| Commercial authority | Documented approval for deployment, spending, store listing, advertising or taking payments as applicable |
| Real release | Actual release URL/date, qualified price, support owner and release evidence only after all necessary gates |
| Actual operations | Private verified orders/refunds/payouts, actual costs and support workload; redacted aggregate only if approved |

## Decision

- [ ] All applicable evidence verified, no unresolved blocking defect or unapproved action.
- [ ] Independent review where required.
- [ ] Actual commercial permission established (no inferred permission from this template).
- [ ] Correct system updated: build stages via the canonical registry; actual commercial release and accounting evidence separately.

If any item fails, record blocker/resolution, retain evidence and retest. A public prototype, licence, demo, planned price or document does not prove readiness, paid sales or profit.

## Mandatory editorial and product-quality evidence

Use the [product quality standard](../docs/product-quality-standard.md) and exact-ID [quality register](../registry/product-quality-register.csv). Verify source claims, remove generic filler and duplicated scope, ground compatibility in actual tests, provide a concrete first-use check and qualified delivery package. A bounded scan, documentation revision or simulated delivery is not independent factual, native spreadsheet or commercial acceptance.

## Cross-platform and full-stack completion

Apply the [platform/stack gate](../quality/platform-support/README.md). Verify actual supported OS/device/host combinations, portable alternatives, exact tested formats and every applicable stack layer with version-bound records. Document exclusions and justified inapplicable layers. Do not market unqualified compatibility, CAD fabrication claims or a static demonstration as a fully working application.

## First spreadsheet offer preflight

Run `python3 scripts/pilot_launch_preflight.py` to reconcile the exact current OP-001, OP-010 and OP-011 delivery bytes, manifest, recorded native Calc scenarios and synthetic delivery receipts. The report identifies the remaining human, platform, checkout and release gates and never authorises a commercial release. See [pilot preflight](pilot-launch-preflight.md).
