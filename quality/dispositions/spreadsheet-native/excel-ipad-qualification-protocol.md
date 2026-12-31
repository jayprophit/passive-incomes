# Microsoft Excel and iPad qualification protocol (outstanding — requires human tester)

**Status:** NOT passed. The existing `calc-rehearsal.json` / `calc-adverse-rehearsal.json` / stable LibreOffice run qualify LibreOffice Calc only. This protocol is how to remove the Excel/iPad blocker with real evidence.

## Downloadable device-test worksheet kit

[Download the disposable v0.2 qualification kit](device-qualification-kit-v0.2.zip) (412,768 bytes; SHA-256 `a4faafae79bde15e55fef70ad7baf528e2aa011382d53c01876034ea2925dd69`).
The ZIP includes 16 preseeded XLSX files (one documented and one adverse-boundary case per eight unique component workbooks), a printable local HTML guide, a blank observations CSV containing all 140 expected checks, a source/fixture hash manifest and the original licence. The three pilot offers OP-001, OP-010 and OP-011 reuse these eight component workbooks.

This kit reduces manual typing for a named tester on iPad or desktop. Extract locally, open the individual fixture files in the actual spreadsheet application, and force recalculation instead of trusting file previews or formula caches. Enter observed values in the blank observations CSV or use the printed guide. Every check begins NOT TESTED; the kit is **not native Excel, GUI, accessibility, independent or commercial release evidence**. Test actual licensed product originals separately too: seeded test copies do not qualify manual-entry, data-validation, original-file opening or print/export behaviour.

Build/verify, if you have Python on a computer:

```bash
python3 scripts/build_device_qualification_kit.py --output /tmp/device-kit.zip
python3 scripts/build_device_qualification_kit.py --check quality/dispositions/spreadsheet-native/device-qualification-kit-v0.2.zip
python3 -m unittest discover -s tests -p test_device_qualification_kit.py -v
```

The integrity checks compare exact source-bound OOXML member contents, verify all expected cells/formulas and clear formula caches. Each packet records exact member hashes; compression bytes can vary by Python/zlib version without changing OOXML contents. No original or licensed delivery edition is changed.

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
