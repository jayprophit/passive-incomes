# Production architecture blueprint (future target — prototypes are not production)

**Status:** design guidance informed by open-source/proprietary landscape review (`docs/inspiration-landscape.md`). None of these components are deployed or certified. Prototypes remain local-first SQLite apps with optional auth/rate-limit/TLS baseline.

## 1. Current prototype baseline
- Static PWA + Python stdlib HTTP API + single-file SQLite
- Append-only audit_events log (metadata actions; no actor identity beyond local placeholder)
- Optional Basic/Bearer auth, in-memory rate limit, CSP/security headers, loopback default, optional TLS
- JSON export and validated restore
- No real payments, custody, tokens, wallets, exchange links, identity verification or live trading

## 2. Target production topology
```
Client (PWA/mobile)
  → WAF/CDN + TLS termination
  → Reverse proxy / API gateway (rate limits, request size, timeouts)
  → Application API replicas (stateless, versioned REST/JSON)
  → PostgreSQL (primary + backups + PITR) with migrations and row-level ownership
  → Append-only audit/event store (hash chain or WORM storage)
  → Queue for email/exports/webhooks (outbox pattern)
  → Object storage for attachments/exports (encrypted, short-lived URLs)
  → Secrets manager + key management
  → Identity provider (SSO/OIDC, MFA, RBAC/ABAC) + admin break-glass
  → Observability: logs/metrics/traces, SLOs, alerts, error tracking
  → Backups, restore drills and DR runbook
```

## 3. Control requirements
| Area | Production expectation | Prototype gap |
|---|---|---|
| Identity | OIDC/SSO, MFA, RBAC, least privilege, session expiry, break-glass audit | Local Basic/Bearer only; no user accounts/roles |
| Secrets | Central secrets manager, rotation, no env files in git | Environment variables/manual ops |
| Policy | Policy-as-code gates for approvals/limits/exports | Application checks only |
| Data | Encryption at rest/in transit, retention, DSR export/delete, DPIA, field minimisation | SQLite local; no retention automation |
| Audit | Immutable append-only event log, actor/IP/reason, tamper evidence, alerting | Metadata log; no tamper evidence/actor login |
| Reliability | HA, automated backups, PITR, restore drills, SLOs, circuit breakers | Single local DB; export/restore CLI only |
| Supply chain | Pinned dependencies, SBOM, scanning, signed builds, CI gates | Stdlib only; no third-party deps; workflow validation |
| Abuse | WAF, distributed rate limits, quotas, fraud/velocity checks, moderation | In-memory per-process rate limit |
| Money/tokens | Explicitly excluded until licensed, legally reviewed and independently audited | No custody/payments/tokens/payouts |
| AI | Model inventory, evaluations, human oversight, cost metering, data processing terms | No live AI/model calls |

## 4. Phased implementation
1. **Phase A (done/in repo):** local audit log, deterministic DB connection closing, schema/import checklists, API contract templates, tests.
2. **Phase B:** real user accounts with OIDC/MFA, Postgres migrations, server-side permission tests, immutable audit with actor/reason, backup/PITR drill.
3. **Phase C:** browser/accessibility qualification across Chromium/Firefox/WebKit and mobile; performance/security test; independent review.
4. **Phase D:** external integrations only after legal/security/compliance approval (payments, identity, data providers); never enable custody/live trading by default.
5. **Phase E:** production readiness review, incident response, support/SLA, privacy/DPIA, pen test and staged rollout.

## 5. Non-negotiables
- No claim of compliance certification from using patterns or listed standards.
- No live funds, tokens, custody or exchange credentials in prototypes.
- No pay-to-win, pyramid referral, dark patterns or guaranteed returns.
- AI advisory only for high-stakes decisions; deterministic rules and human review remain authoritative.
