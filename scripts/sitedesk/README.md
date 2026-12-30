# Site Desk build and verification

The [handover guide](../../docs/site-desk.md) covers normal use. OP-198 combines the four new registers and preserves six source packages. Existing OP-195 and OP-307 supply their original backup validators. OP-202 supports dated staff/course histories alongside the OP-103 certificate workbook. OP-203 tracks tasks on a specific asset alongside OP-104 inventory. No original workbook is rewritten.

## Rebuild

From the repository root use Python 3.10+, ReportLab 4.4.10 and PyMuPDF 1.26.6 for package and form reproduction. Browser use requires no package installation. The optional local server uses the Python standard library.

```bash
python3 scripts/sitedesk/make_desk.py
python3 scripts/sitedesk/qualify.py
python3 -m unittest discover -s tests -p 'test_site_desk*.py' -v
```

The builder writes the four standalone ZIPs before embedding them in the bundle with the two existing ZIPs. The manifest records all six component paths. The HTML includes the original diary or hire model only in editions which accept that data. The generated server uses the existing Staybook loopback HTTP handler with the Site Desk validator and its own database. This preserves the prior Staybook bytes. An earlier packaging error omitted the handler’s request-length check dependency. The packaged HTTP tests now run writes, rejections and restart recovery in each edition.

The tests use Node for the packaged JavaScript. ChromeDriver checks downloads, imports, editing and restoring at 360, 820 and 1366 CSS pixels. Missing ChromeDriver skips the local browser test and fails the hosted run. Viewport checks do not cover physical devices or native viewers. The PDF check compares page sizes and field rectangles, fills each widget, renders and reopens the copies in memory. The originals stay blank.

## Model and storage

- Each `site-desk/1` file has a review date, file reference, example marker, exact set of registers and compact issued-hire snapshot. Every save is validated. GET and POST on `/api/snapshots` list or append versions. GET on `/api/snapshots/{id}` returns a version for that edition. File paths and database contents are never exposed as static downloads.
- Reference comparisons ignore ASCII case. A duplicate ID within a register or a second completion for the same pair and date is rejected. Later records do not supersede a completion until their date is reached. Changing the date recovers the relevant previous reminder.
- The task tracker stores supplied review dates. It makes no inference about technical intervals, credentials, equipment condition or suitable work assignments. No automatic communications, booking or payments are implemented.
- Independent review, physical device and printing trials, accessible interaction checks, customer evidence and any commercial release remain separate gates.
