# Native spreadsheet recalculation — Batch 006 delivery editions

Source revision for these checks: `5359aaeec389e2f36ee65f44c952fb53ac6c6b1a`.
The ten licensed editions and eight unique component workbooks are pinned by the [Batch 006 manifest](../../../products/evidence/batch-006-delivery-editions.json). Exact original artifacts are unchanged. Bundles reuse the same component bytes and worked examples.

## Actual native execution

The [first documented-example rehearsal](calc-rehearsal.json) recorded actual headless **LibreOfficeDev Calc 26.8.0.0.alpha0** execution. A development build is not representative of every stable LibreOffice version or of Microsoft Excel.

| Workbook | Documented expected cells passed | Scope |
|---|---:|---|
| OP-001 | 11 | Timesheet and gross pay, overtime, overnight shifts |
| OP-002 | 12 | Income, expense and net cash record |
| OP-003 | 10 | Invoice register, outstanding/paid/overdue status and draft line |
| OP-004 | 6 | Opening cash, forecast and incomplete year outputs |
| OP-008 | 8 | Job register, action link and review dates |
| OP-101 | 19 | Mileage and vehicle cost calculations |
| OP-103 | 5 | Training and evidence review dates |
| OP-104 | 6 | Asset records and service review |
| **Total** | **77** | **8 unique workbooks; 10 verified edition packages** |

All expected cells still contained formulas, matched the expected result, and exported with zero formula error cells. Inputs were typed Excel serial dates/times, numbers and text in temporary test fixtures. Formula caches were removed before native execution and fresh results were inspected. No original or delivery edition was modified.

A first larger single-process adverse-case batch timed out after 240 seconds and did not establish full adverse-case coverage. The new runner isolates each conversion, records individual failures and supports bounded parallelism. This technical timeout is not evidence of a workbook defect or a pass. The subsequent [isolated adverse-case rehearsal](calc-adverse-rehearsal.json) executed eight scenarios and passed **63/63** additional cell checks with zero formula-error cells. Combined actual native evidence: **140/140** expected cells across 16 scenarios and eight unique workbooks. The timed-out earlier batch remains an unsuccessful run, superseded by the successful bounded retry.

## Reproduction

Run with an actual installed LibreOffice Calc:

```bash
python3 scripts/native_spreadsheet_qualification.py --scenario documented --output /tmp/calc-documented.json
python3 scripts/native_spreadsheet_qualification.py --scenario adverse --output /tmp/calc-adverse.json
python3 -m unittest discover -s tests -p test_native_spreadsheet_qualification.py -v
```

The harness's automated tests validate edition/component identity, fixture typing, preservation, formula-cache removal and comparison correctness; those tests do not require a spreadsheet engine and therefore are not native execution evidence. The native command fails if Calc is unavailable or individual calculations fail. The adverse scenarios cover an impossible break, negative cash entry, overpaid invoice, a valid zero quantity, a missing forecast receipt, an unresolved job link, backwards mileage/zero fuel volume, evidence marked checked without evidence ID and duplicate asset IDs.

## Stable LibreOffice qualification (v3.1.0)

[stable-libreoffice-rehearsal.json](stable-libreoffice-rehearsal.json) records an actual GitHub Actions Ubuntu runner execution on **LibreOffice 26.2.7.3 620(Build:3)** (stable package `libreoffice-calc`), run 2026-12-29 against the same manifest-pinned editions and workbooks:

- 10/10 editions; 8/8 unique workbooks; 16 scenarios; **140/140 cell checks passed**; 0 formula-error cells.
- Covers both documented-example and adverse-boundary scenarios.
- Reproduce via `.github/workflows/native-stable-calc.yml` (`workflow_dispatch`) or locally: `python3 scripts/native_spreadsheet_qualification.py --scenario both --output stable-libreoffice-rehearsal.json`.

This narrows the stable LibreOffice blocker for these scenarios. **Microsoft Excel, Excel for iPad, GUI/visual layout, data-validation UI, touch/mobile and independent reproduction remain outstanding.** See [Excel/iPad qualification protocol](excel-ipad-qualification-protocol.md).

Still required: Microsoft Excel and iPad on target devices, visual layout and data-validation behaviour, user workflow feedback, appropriate factual/rights review, independent reproduction, actual provider test-mode checkout and commercial approval. This is not payroll, accounting, tax or safety certification.
