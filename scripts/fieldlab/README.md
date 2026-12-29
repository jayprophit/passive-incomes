# Field Lab

| Product | Start on a phone or tablet | Editable pack |
|---|---|---|
| OP-096 · Plotmarks | [View two scale drawings](../../products/OP-096/Plotmarks.pdf) | [Blank SVG and DXF profiles, six-label editor and local archive](../../products/OP-096/README.md) |
| OP-105 · Paper Bridge Lab | [View the investigation, worksheet and answers](../../products/OP-105/Paper-Bridge-Lab.pdf) | [Offline recorder, CSV results and local archive](../../products/OP-105/README.md) |

Both ZIPs contain an offline `index.html`, an A4 PDF and an optional Python service. Extract before use. Opening a PDF in a file preview does not require the service. Use a browser that runs local HTML for the interactive tools.

## Data flow

The page validates the current project and exports a versioned JSON file. Plotmarks generates an SVG using text nodes. The bridge recorder calculates results from the entered whole-millimetre readings and exports CSV. Neither page requires an account or a remote API.

For saved versions, `python3 server.py` serves only the extracted page and its local archive. It binds to IPv4 loopback on port 8096 or 8105. The server accepts a JSON project only for the product in `product.txt`. It applies size, origin, host, field and type checks before insertion into SQLite. The database is unencrypted. Keep it local and omit personal information.

| Request | Behaviour |
|---|---|
| GET /api/projects | Return local IDs and UTC timestamps, newest first |
| POST /api/projects | Validate one project, insert a new snapshot and return its ID |
| GET /api/projects/{id} | Read a snapshot for this product or return 404 |

## Reproduce from repository root

1. Run `python3 scripts/fieldlab/build.py` with Python 3.12 and ReportLab 4.4.10. The build emits the archives, PDF previews and hashes. The browser code and service use no third-party runtime libraries.
2. Run `python3 scripts/fieldlab/qualify.py` with Inkscape, ezdxf, PyMuPDF and Pillow to inspect the actual archives. The [recorded native checks](../../products/evidence/batch-fieldlab-native-tests.json) list the engines used. Re-run the quality guide generator and platform register if package bytes change.
3. Run `python3 -m unittest discover -s tests -p 'test_fieldlab*.py' -v`. Hosted CI requires ChromeDriver. It runs offline export and restore at 360, 820 and 1366 CSS pixels, plus local save and reload on the wide layout. A local environment without ChromeDriver reports a skip. The HTTP persistence, validation and geometry tests need Python only.

## Before offering the products

- **Plotmarks** needs a physical scale and material trial, lettering checks in the intended editor and review with a maker. The drawings are nominal profiles. They contain no machine settings.
- **Paper Bridge Lab** needs a supervised trial, review of measurement practicality and educator feedback. The example readings are invented to teach means, ranges and units.
- Device and accessibility checks, rights review, demand, fulfilment and independent acceptance remain open. Proposed service prices are hypotheses. No paid order or listing is created by these files.
