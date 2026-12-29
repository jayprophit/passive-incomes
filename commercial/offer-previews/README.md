# Non-transactional offer preview

Open `index.html` in a local clone of this repository. Download links resolve to the three licensed v0.2 delivery editions (OP-001, OP-010 and OP-011) and the five other original public prototype artifacts. Original artifact paths and hashes are retained separately from delivery paths and hashes. Categories are filterable. This page is not deployed, has no checkout, sends nothing, and does not collect customer data. The prices are the original catalogue planning estimates, **not validated retail prices**. Public prototype downloads are available to anyone under their included terms; paid service ideas would supply genuine additional value rather than claim exclusivity.

- [Buyer guide](buyer-guide.md): artifact-grounded product scope, example uses and limitations.
- [Offline order and delivery rehearsal](checkout-rehearsal.md): synthetic SQLite state transitions and exact-byte delivery; no payment-provider integration.
- `offers.json`: version-linked artefact details, scope, price hypotheses, limitations and no-checkout state.
- `simulated-delivery-evidence.json`: exact-byte copy, ZIP extraction and synthetic receipt evidence for eight candidate packages (including the roadmap’s first candidate, OP-001); no customer or sale.
- Rebuild with `python scripts/build_pilot_offers.py`.
- Before commercial release, follow the [launch gate plan](../../docs/launch-candidates.md). Test with real buyers only in an approved process; verify price, supported environments, rights, checkout, delivery, support and costs.

- [Native Chrome qualification](../../quality/dispositions/pilot-browser/README.md): real responsive viewport, keyboard, local search and download checks via the hosted runner; no payment integration.
