# Consensus and decision model

Used for catalogue, open-source, governance and any protocol/community decisions. Not legal advice.

## Methods by decision type

| Decision type | Method | Threshold / fallback |
|---|---|---|
| Routine docs/typos | Lazy consensus | Merge after short review window if no objection |
| Product scope / release gate | Maintainer proposal + explicit approval | Accountable owner approves after evidence checklist |
| Legal terms / privacy / security control changes | Review + recorded decision | Qualified reviewer/owner approval before publication |
| Protocol/Nostr/blockchain write features | RFC + security review + explicit config opt-in | No default-on writes; rollback plan required |
| Treasury/protocol upgrades (if any) | Documented multi-signature / supermajority | No single-key control; independent review |
| Disputes | Escalation to owner with recorded rationale | If unresolved, pause change (status quo) |

## Principles
- **Rough consensus is not unanimity.** Objections must be documented and answered.
- **Security and legal blockers override feature velocity.**
- **Consent:** no silent opt-in to publishing, payments, telemetry or data licensing.
- **Transparency:** decisions, conflicts and evidence links go in `decision-log.csv`.
- **Forkability/exit:** open licence lets others fork; no lock-in promises beyond recorded commitments.
