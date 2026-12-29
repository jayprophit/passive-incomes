# Threat model template

## Assets
[PLACEHOLDER: records, credentials, treasury data, personal data, availability]

## Actors
[PLACEHOLDER: anonymous user, account holder, admin, insider, attacker, third-party provider]

## Trust boundaries
Browser ↔ API ↔ SQLite ↔ backup/export ↔ external provider. State TLS/auth/rate-limit assumptions.

## Threats and controls
| Threat | Example | Likelihood | Impact | Control | Residual risk |
|---|---|---|---|---|---|
| Unauthorised access | Stolen password | [PLACEHOLDER] | High | MFA/RBAC/secrets manager | [PLACEHOLDER] |
| Injection | Malformed JSON/SQL | [PLACEHOLDER] | High | Parameterised SQL/validation | [PLACEHOLDER] |
| XSS | User content in UI | [PLACEHOLDER] | Medium | textContent/CSP | [PLACEHOLDER] |
| DoS | Flood requests | [PLACEHOLDER] | Medium | Rate limits/quotas | [PLACEHOLDER] |
| Data loss | Deleted DB | [PLACEHOLDER] | High | Backups/restore tests | [PLACEHOLDER] |
| Privacy breach | Over-retention | [PLACEHOLDER] | High | Minimisation/DPIA | [PLACEHOLDER] |
| Financial abuse | Fake rewards | [PLACEHOLDER] | High | Caps/audit/human review | [PLACEHOLDER] |

## Open questions and review
[PLACEHOLDER]
