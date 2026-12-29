# Offline order and delivery rehearsal

Run from the repository root:

```bash
python3 scripts/pilot_checkout.py --rehearse
python3 -m unittest discover -s tests -p 'test_pilot_checkout.py' -v
```

This is a local SQLite synthetic order lifecycle for the eight existing pinned offers: quote in integer GBP pence, idempotent request, explicitly test-only authenticated event, exact-byte delivery, repeat delivery, refund and refusal of future simulator access. The tests cover invalid/forged events, conflicting event/request identity, refusal before authorisation, concurrency, decline, altered catalogue prices, tampered bytes, refund before delivery and unsafe paths. A temporary database and test signing key are used for the rehearsal. No external payment provider or actual transaction is involved.

The HMAC test adapter is not a production gateway, access-control service or proof of real payment. Refund access to the simulator does not revoke previously granted public MIT rights or downloaded copies. No customers, contact details, card details, live payments, emails, taxes, invoicing, webhooks, storage services or deployment are implemented. CI captures machine-readable test results; the real provider-specific sandbox, supported runtime, qualified product/buyer testing, licences, privacy, support, refund and commercial approval gates remain outstanding. Use the existing public preview for demonstrations.

The three spreadsheet offers now rehearse the v0.2 licensed delivery edition bytes. Original artifact hashes and paths remain separately checked; the other five offers use their existing prototype files.
