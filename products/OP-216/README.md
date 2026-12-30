# OP-216 — Outstanding money statement

**Build stage: prototype · original artifact**

Reconcile recorded charges, payments and credits for one account in one currency. An arithmetic summary. It does not establish a debt, request payment, apply interest or collect money.

[Original artifact](OP-216_Balance_statement.zip)

## First use

Open the [fillable worksheet and worked example](Balance_statement.pdf) for manual entry. For automatic checks, extract the ZIP, open `index.html` and choose **Try example**.

GBP 146.13 in charges less GBP 100.00 paid and GBP 6.13 credit leaves GBP 40.00. Choose **New file** for your own entries. Use **Save JSON** before closing. [All five sheets in one file](../staybook/README.md).

## Evidence and boundaries

Charge, payment, credit and overpayment calculations tested. No collection or payment service. Offline HTML, fillable A4 form and optional local Python/SQLite archive. Physical device, independent and commercial acceptance pending.

Original SHA-256: `479c859aab1702fab42a18f83b9ae169960d4de07127dcc8423455b2e8b065ca`

[Artifact manifest](../evidence/batch-staybook-manifest.json) · [Recorded tests](../evidence/batch-staybook-native-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
