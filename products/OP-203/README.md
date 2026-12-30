# OP-203 — Equipment maintenance register

**Build stage: prototype · original artifact**

Trace service records by equipment code and task. Each task has its own next review. This record does not set service intervals, assess condition or give permission to operate equipment.

[Original artifact](OP-203_Maintenance_register.zip)

## First use

Extract the ZIP and open `index.html`. Choose **Try example** or open the [fillable A4 form](Maintenance_register.pdf) for manual use.

A-7 has two current tasks. One is overdue, the other is due within seven days. The first entry is in history. Choose **New file** to start fresh. Save JSON before closing. [Supervisor edition](../OP-198/README.md).

## Evidence and boundaries

Latest entry per asset and task controls its reminder. Tested separate tasks and restoring an earlier record. Service dates come from user records. Offline browser, manual PDF and optional local SQLite archive. Physical device, independent and commercial acceptance pending.

Original SHA-256: `6c44c7709914e6b037576603b30b25f758263ff9c9d54867949153f350fbb64f`

[Artifact manifest](../evidence/batch-sitedesk-manifest.json) · [Recorded tests](../evidence/batch-sitedesk-native-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
