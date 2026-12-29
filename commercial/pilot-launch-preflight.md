# First commercial spreadsheet pilots

Start with the contractor-administration bundle (OP-011), the standalone timesheet
(OP-001), and the small-business finance starter (OP-010). Each reuses an exact
existing public licensed edition; there is no exclusive-access claim or new
workbook version. The contractor offer is the first practical workflow candidate.
Test quotes remain hypotheses for optional support/convenience rather than paid
orders; no demand, sales or release are implied.

| Offer | Public delivery | Recorded Calc scenarios | Recorded cell checks | Test quote |
|---|---|---:|---:|---:|
| OP-001 Timesheet | [v0.2](../products/OP-001/delivery/OP-001_Delivery_Edition_v0.2.zip) | 2 | 19 | £9 |
| OP-011 Contractor bundle | [v0.2](../products/OP-011/delivery/OP-011_Delivery_Edition_v0.2.zip) | 10 | 88 | £39 |
| OP-010 Finance starter | [v0.2](../products/OP-010/delivery/OP-010_Delivery_Edition_v0.2.zip) | 8 | 71 | £29 |

The counts overlap because bundles reuse the original timesheet and other
components. The source report covers eight unique workbooks, 16 scenarios,
140 cell checks and zero formula errors on **recorded headless LibreOffice
26.2.7.3**. These are not native Microsoft Excel, physical-device or customer
acceptance checks.

## Read-only qualification preflight

```sh
python3 scripts/pilot_launch_preflight.py
python3 -m unittest discover -s tests -p test_pilot_launch_preflight.py -v
```

The script checks all ten immutable delivery editions against their manifest
and original components; verifies every scenario, expected cell and result in
the recorded Calc report; binds offer metadata and the simulated exact-byte
delivery receipt to the current editions; and reports unresolved release gates.
It refuses missing, duplicated, false-pass or stale evidence. CI records the
machine-readable output. This is evidence reconciliation, not a new native
Calc run, independent review, payment or release decision.

## Owner-side steps before launch

1. Reproduce the declared examples on the actual target Microsoft Excel/iPad
   and any other intended spreadsheet environment; independently review the
   workbook workflow, accessibility, rights and privacy.
2. Show a synthetic walkthrough to consented target users, confirm the value
   of guided setup or support beyond the publicly licensed files, and record
   objections and willingness to pay. Do not store buyer records publicly.
3. Confirm the real storefront/support scope and fees. Rehearse the approved
   payment-provider test mode, delivery of the exact edition and refund route.
4. Only after these relevant checks and explicit release authority, record the
   actual launch URL, final price, support owner and version. Leave all three
   products at prototype until the actual applicable gates are met.

See the [release checklist](release-checklist.md) and [original candidate
roadmap](../docs/launch-candidates.md).
