# Non-transactional offer preview

Open `index.html` in a local clone of this repository. Download links resolve to the existing public prototype artifacts. Categories are filterable. This page is not deployed, has no checkout, sends nothing, and does not collect customer data. The prices are the original catalogue planning estimates, **not validated retail prices**. Public prototype downloads are available to anyone under their included terms; paid service ideas would supply genuine additional value rather than claim exclusivity.

- `offers.json`: version-linked artefact details, scope, price hypotheses, limitations and no-checkout state.
- `simulated-delivery-evidence.json`: exact-byte copy, ZIP extraction and synthetic receipt evidence for eight candidate packages (including the roadmap’s first candidate, OP-001); no customer or sale.
- Rebuild with `python scripts/build_pilot_offers.py`.
- Before commercial release, follow the [launch gate plan](../../docs/launch-candidates.md). Test with real buyers only in an approved process; verify price, supported environments, rights, checkout, delivery, support and costs.
