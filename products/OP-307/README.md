# OP-307 — Equipment hire management

**Build stage: prototype · original artifact**

Portable offline multi-record hire board for planned issue and return dates, factual status, review-date reminders and record export.

[Original artifact](OP-307_Equipment_Hire_Board.zip)

## First use

Extract ZIP and open `EquipmentHire.html` in an actual browser. Add a planned hire reference, equipment, job, quantity and dates. Edit when issued or returned.

Choose review date for return reminders. Save JSON backup manually; reopen to resume, export CSV or print visible records. No booking, cost, equipment availability or safety claim. Device and buyer validation remain open.

## Evidence and boundaries

Portable offline hire board: validated booking dates, status/issue/return records, case-insensitive unique hire references, review-date return reminders, JSON backup/reopen, CSV and print. Local model tests passed; device, PDF, accessibility, buyer and commercial gates open. No hire agreement, payment, actual availability or safety claim.

Original SHA-256: `abb510725656059c94421815f50f6282b70de770f00b6c9113630f7dee532464`

[Artifact manifest](../evidence/batch-equipment-manifest.json) · [Recorded tests](../evidence/batch-equipment-hire-local-tests.json) · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)
