# Microsoft Excel and iPad qualification protocol (outstanding — requires human tester)

**Status:** NOT passed. The existing `calc-rehearsal.json` / `calc-adverse-rehearsal.json` / stable LibreOffice run qualify LibreOffice Calc only. This protocol is how to remove the Excel/iPad blocker with real evidence.

## Devices / software (record exact versions)
- Windows Microsoft Excel (Microsoft 365 current channel) — version: ______
- macOS Microsoft Excel — version: ______
- iPad Excel app (iPadOS) — device/OS/Excel version: ______
- Optional Excel on the web (browser/version): ______

## Procedure per workbook and licensed delivery edition
1. Verify artifact SHA-256 matches `products/evidence/batch-006-delivery-editions.json`.
2. Open a disposable copy only. Enable editing; do not save over original.
3. Recalculate all (`Ctrl+Alt+F9` / Excel for iPad recalculate).
4. Enter the documented-example inputs and the adverse-boundary inputs from `scripts/native_spreadsheet_qualification.py`.
5. Check every expected cell; record actual value/formula/error. Screenshot or export evidence with version/device/date.
6. Check layout, data validation, frozen panes, print/export to PDF, and file-open warnings.
7. Record PASS/FAIL in a signed JSON/table; retain failures; do not overwrite prior evidence.

## Sign-off template
- Tester (human): ______  Date: ______  Evidence paths/SHA-256: ______
- Editions tested: 10/10? __  Workbooks: 8/8? __  Checks passed: __/140
- Blockers/defects: ______
- Result: PASS / PARTIAL / FAIL (only a named human tester may mark PASS)
