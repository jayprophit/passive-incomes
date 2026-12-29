# Production hardening of built apps

Seven full-stack prototypes (OP-043, OP-045, OP-803, OP-804, OP-816, OP-819, OP-828) received a standard-library v3.0.0 hardening baseline. See `quality/hardening-review.md` for the review record.

## Controls added
- **Authentication (optional, fail-closed when required):** HTTP Basic (browser prompt) or Bearer token, constant-time comparison. Enable with `APP_REQUIRE_AUTH=1` plus credentials.
- **Security headers/CSP:** `X-Content-Type-Options`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`, CSP and no-store cache.
- **Rate limiting:** in-memory per-IP `APP_RATE_LIMIT_PER_MIN` (default 120). Resets on restart.
- **TLS:** optional `--certfile` + `--keyfile` using Python `ssl`, minimum TLS 1.2.
- **Startup validation:** refuses non-loopback without auth (unless explicit insecure override); production refuses missing auth or non-loopback without TLS/reviewed proxy.
- **Restore/import:** `app/restore.py` validates an `/api/export` JSON backup, rejects unknown tables/columns and replaces data transactionally (`--yes` required).
- **Tests:** each app has DB tests plus `test_production.py`; OP-819 zip has production checks.

## Example run
```sh
APP_ENV=production APP_REQUIRE_AUTH=1 APP_AUTH_USER=admin \
APP_AUTH_PASSWORD='replace-me' APP_AUTH_TOKEN='long-random-token' \
python3 app/server.py --host 127.0.0.1 --port 8080 \
  --certfile cert.pem --keyfile key.pem
```

Restore:
```sh
python3 app/restore.py backup.json --yes
```

## Honest limits
Not penetration-tested, not independently audited, no MFA/RBAC, no distributed rate limit, no backup scheduler, no monitoring, no cloud sync. All remain prototypes; customer and legal/privacy/tax gates remain open.
