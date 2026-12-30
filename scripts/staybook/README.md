# Staybook development notes

[Use the combined edition or choose an individual sheet](../../products/staybook/README.md). The suite uses the same five definitions and engine as the single editions. It has no additional opportunity ID. The [manifest](../../products/evidence/batch-staybook-manifest.json) pins the five source ZIPs, the combined edition and all printable files.

## Reproduce the packages

From the repository root use Python 3.10 or newer, ReportLab 4.4.10 and PyMuPDF 1.26.6 for the local PDF build and checks. The HTML has no runtime package dependencies. The archive server uses only the Python standard library.

```bash
python3 scripts/staybook/make_staybook.py
python3 scripts/staybook/qualify.py
python3 -m unittest discover -s tests -p 'test_staybook*.py' -v
```

Rebuilding writes the ZIPs and evidence. Keep original hashes alongside the matching registry version. The PDF check re-renders the originals, compares the bytes inside the downloads, tests A4 bounds and saves a distinct short test value in every field in memory. It never writes test entries into a published PDF.

The test suite checks the shipped JavaScript with Node, compares it with day-by-day Python Decimal calculations and starts each extracted Python service twice. ChromeDriver exercises the pages at 360, 820 and 1366 CSS pixels and the suite against the local service. Missing ChromeDriver skips the local browser exercise and fails it on hosted CI. These widths simulate layouts. Hardware, other browsers, physical print and a separate review still need qualification.

## Storage contract

- `catalogue.py` defines each form and fictional records. `model.js` checks whole projects, sorts entries for display, calculates in minor units and quotes exported CSV cells. `app.js` updates the view and handles explicit file operations.
- The `staybook/1` document includes the unit reference, currency, practice marker and complete set of sheets for its edition. Open a JSON file in the edition that created it. Exported CSV files are reports.
- Start the optional local service with `python3 server.py --port 0` from an extracted download. Use the printed IPv4 loopback address. The service exposes the page, GET and POST on `/api/snapshots` and GET on `/api/snapshots/{id}`. Writes require same-origin JSON. The server validates each project before inserting a new row. It never updates a previous version.
- SQLite defaults to `Staybook.sqlite3` in the extracted folder. Supply `--db` to change the path. Stop the service before copying the database. To recover a version, restart the same edition, select its snapshot and export JSON. Keep backups private.
- The service is for a single trusted local user. It has no authentication or encryption. Do not publish it on a network or store sensitive data. Use the HTML alone if you only need portable files.

## Review boundaries

OP-212 to OP-216 are new implementations of the five catalogue entries. They do not replace the separate OP-102 spreadsheet awaiting source verification. The public tools are free. The proposed one-unit setup service needs a device trial, a timed walkthrough using fictional data, host feedback, price validation and owner approval before a sale.
