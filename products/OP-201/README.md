# OP-201 — Contractor job management dashboard

**Build stage: prototype · original artifact**

Compare planned work with recorded progress. Check open reports and hired items before handover. Progress is the latest figure entered. A review date changes reminders, without reconstructing historical output or certifying completion.

[Original artifact](OP-201_Job_dashboard.zip)

## First use

Extract the ZIP and open `index.html`. Choose **Try example** or open the [fillable A4 form](Job_dashboard.pdf) for manual use.

Yard A shows 12 of 20 bays complete (60%). One job has passed its target date. One hired unit is overdue. Choose **New file** to start fresh. Save JSON before closing. [Supervisor edition](../OP-198/README.md).

## Evidence and boundaries

Progress uses one unit type per job. Tested equipment hire import and date-based counts, including a return on the review date. Offline browser, manual PDF and optional local SQLite archive. Physical device, independent and commercial acceptance pending.

Original SHA-256: `27c93000870870ac84d9029b2a1ae3ef7a95c16a33c9a25a1b90097ec2c7e3cb`

[Artifact manifest](../evidence/batch-sitedesk-manifest.json) · [Recorded tests](../evidence/batch-sitedesk-native-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
