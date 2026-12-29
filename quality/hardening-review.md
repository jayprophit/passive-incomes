# Production hardening review (2026-12-29, v3.0.0)

**Scope:** OP-043, OP-045, OP-803, OP-804, OP-816, OP-819, OP-828.

## Added
- Optional Basic/Bearer authentication with constant-time comparison (`production.py`).
- Security headers/CSP; loopback default; fail-closed startup checks for production/non-loopback missing auth/TLS.
- Optional TLS (`--certfile`/`--keyfile`, minimum TLS 1.2 via Python `ssl`).
- In-memory per-IP rate limit (`APP_RATE_LIMIT_PER_MIN`, default 120).
- Validated JSON restore CLI (`restore.py`) with table/column/type checks and transaction replacement.
- Tests: 6 app dirs run 5 tests each (2 DB + 3 production/restore); OP-819 zip runs 3 tests.

## Not claimed
- No external penetration test, third-party security audit, certification, MFA/RBAC, distributed rate limit, WAF, managed backups, monitoring/alerting, cloud deployment or uptime SLA.
- All remain **prototypes**; business/customer validation and legal/privacy/tax review outstanding.

## Reproduce checks
```sh
for op in OP-043 OP-045 OP-803 OP-804 OP-816 OP-828; do python3 -m unittest discover -s products/$op/app/tests -q; done
```
