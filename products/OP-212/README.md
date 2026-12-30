# OP-212 — Prorated accommodation charge calculator

**Build stage: prototype · original artifact**

Compare dates and rates. The departure date does not count as a night. A calculation from the dates and rate you enter. It cannot decide what an agreement requires.

[Original artifact](OP-212_Stay_charges.zip)

## First use

Open the [fillable worksheet and worked example](Stay_charges.pdf) for manual entry. For automatic checks, extract the ZIP, open `index.html` and choose **Try example**.

5 nights, split into 3 in February and 2 in March. The total is GBP 146.13. Choose **New file** for your own entries. Use **Save JSON** before closing. [All five sheets in one file](../staybook/README.md).

## Evidence and boundaries

Calendar-month, weekly and nightly charges matched 189 comparison cases. Check the agreed basis separately. Offline HTML, fillable A4 form and optional local Python/SQLite archive. Physical device, independent and commercial acceptance pending.

Original SHA-256: `faf1a395f8f8058901e5498769d29563cd9b1b7538b03fc450dbd5e7c740ac37`

[Artifact manifest](../evidence/batch-staybook-manifest.json) · [Recorded tests](../evidence/batch-staybook-native-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
