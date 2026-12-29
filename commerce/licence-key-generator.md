# Licence key generator (offline prototype)

`scripts/licence_key_tool.py` creates and verifies HMAC-signed keys with Python standard library only. It is a **simple offline licence artefact**, not DRM, activation, revocation or secure entitlement infrastructure.

```sh
export LICENCE_SECRET='replace-with-long-random-secret'
python3 scripts/licence_key_tool.py issue --product BIZ-001 --buyer buyer@example.invalid --order ORD-001 --expires 2027-12-31
python3 scripts/licence_key_tool.py verify PI1.... --product BIZ-001
```

Never commit `LICENCE_SECRET`. Keys contain only product, email, order/expiry and signature; treat as personal data if tied to a buyer. For real entitlement checks use a server-side store and qualified privacy/security review.
