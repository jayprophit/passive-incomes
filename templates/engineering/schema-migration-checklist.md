# Schema migration checklist

- Current schema version and target version: [PLACEHOLDER]
- Migration ID / file / author / date: [PLACEHOLDER]
- Backward/forward compatibility assessment: [PLACEHOLDER]

## Steps
- [ ] Back up database and verify restore on a copy
- [ ] Write forward migration and rollback/roll-forward plan
- [ ] Use transactions; avoid long locks; test on production-sized snapshot
- [ ] Add new nullable/defaulted columns before code depends on them
- [ ] Backfill in batches with idempotency and progress logging
- [ ] Update validation, API docs, OpenAPI, export/import and restore tests
- [ ] Add audit events / migration log entry
- [ ] Verify constraints, indexes and query performance
- [ ] Update schema version in code and docs
- [ ] Run full test suite + restore drill
- [ ] Deploy in stages; monitor errors; document rollback trigger

## Evidence
| Check | Result | Evidence link |
|---|---|---|
| Backup/restore drill | [PLACEHOLDER] | [PLACEHOLDER] |
| Migration applied to copy | [PLACEHOLDER] | [PLACEHOLDER] |
| Rollback/roll-forward tested | [PLACEHOLDER] | [PLACEHOLDER] |
| API/export compatibility | [PLACEHOLDER] | [PLACEHOLDER] |
