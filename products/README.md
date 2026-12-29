# Product library

This is the stable home for public build artifacts corresponding to permanent opportunity IDs. The generated `master/` tree contains catalogue records, not the canonical artifact store.

## Batch 001 — small-business starter products

| ID | Artifact | Stage |
|---|---|---|
| [OP-001](OP-001/README.md) | [OP-001_Timesheet_and_Gross_Pay.xlsx](OP-001/OP-001_Timesheet_and_Gross_Pay.xlsx) | Prototype |
| [OP-002](OP-002/README.md) | [OP-002_Income_and_Expenditure.xlsx](OP-002/OP-002_Income_and_Expenditure.xlsx) | Prototype |
| [OP-003](OP-003/README.md) | [OP-003_Invoice_Draft_and_Tracker.xlsx](OP-003/OP-003_Invoice_Draft_and_Tracker.xlsx) | Prototype |
| [OP-004](OP-004/README.md) | [OP-004_Cash_Flow_and_Profit.xlsx](OP-004/OP-004_Cash_Flow_and_Profit.xlsx) | Prototype |
| [OP-010](OP-010/README.md) | [OP-010_Business_Finance_Starter_Bundle.zip](OP-010/OP-010_Business_Finance_Starter_Bundle.zip) | Prototype |


The first four are distinct blank-input spreadsheet workbooks; OP-010 bundles those four and does not duplicate development. See the [validation evidence](evidence/batch-001-manifest.json).

## Batch 002 — contractor administration toolkit

| ID | Artifact | Stage |
|---|---|---|
| [OP-101](OP-101/README.md) | [OP-101_Mileage_and_Vehicle_Expenses.xlsx](OP-101/OP-101_Mileage_and_Vehicle_Expenses.xlsx) | Prototype |
| [OP-103](OP-103/README.md) | [OP-103_Training_and_Certification_Register.xlsx](OP-103/OP-103_Training_and_Certification_Register.xlsx) | Prototype |
| [OP-104](OP-104/README.md) | [OP-104_Equipment_and_Asset_Register.xlsx](OP-104/OP-104_Equipment_and_Asset_Register.xlsx) | Prototype |
| [OP-008](OP-008/README.md) | [OP-008_Construction_Administration.xlsx](OP-008/OP-008_Construction_Administration.xlsx) | Prototype |
| [OP-011](OP-011/README.md) | [OP-011_Contractor_Administration_Bundle.zip](OP-011/OP-011_Contractor_Administration_Bundle.zip) | Prototype |

Four new workbooks and one bundle that reuses OP-001 and those four workbooks. [Batch 002 evidence](evidence/batch-002-manifest.json).

### Storage and build rules

- Store standalone public artifacts and their evidence at `products/OP-NNN/`; use one permanent ID and link any shared components.
- If the implementation already belongs to an active project, link the exact repo/path, version and evidence in [the build register](../registry/built-products.csv). Do not duplicate or resurrect absorbed repositories.
- Use the [live build dashboard](../registry/BUILD_STATUS.md) for status. Prototype, beta, built and commercially released are distinct stages.
- This public MIT repository contains public artifacts only. Keep proprietary commercial variants, customer data, secrets and third-party assets out of it; cite separately authorised repositories or distribution endpoints where applicable.
- Validate the release gate recorded on the catalogue item before charging customers; store demand evidence and delivery/checkout qualification. Public prototype availability alone is not proof of commercial release.

### Rebuild

The workbook generator is [scripts/build_starter_workbooks.mjs](../scripts/build_starter_workbooks.mjs), requiring the `@oai/artifact-tool` runtime. Run it with an output directory; it generates the XLSX files and local calculation evidence. The Batch 001 bundle uses the four exact exported files. Batch 002: [contractor workbook generator](../scripts/build_contractor_workbooks.mjs); [bundle packager](../scripts/package_contractor_bundle.py).

