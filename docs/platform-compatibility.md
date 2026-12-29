# Platform, OS and device compatibility

**Goal:** make every build usable on as many operating systems, devices and browsers as possible through open standards and portable, dependency-light code — without pretending any single build can literally run on *every* OS or device.

## Compatibility promise

| Product type | Target platforms | How it works |
|---|---|---|
| Batch 001–002 workbooks (`.xlsx`) | Windows, macOS, Linux, ChromeOS; iOS/iPadOS, Android; desktop and mobile | Macro-free OOXML `.xlsx`; open in Microsoft Excel (desktop/mobile/web), LibreOffice Calc, Google Sheets, Apple Numbers (import). Use Google Sheets/Excel web on any OS/device. |
| Template packs (`.zip` of `.md`/`.json`) | Any OS/device | UTF-8 Markdown and JSON inside standard ZIP archives; open with any text editor, browser or unzip tool. |
| Full-stack apps (OP-045, OP-043) | Windows, macOS, Linux as host; any modern phone/tablet/desktop as browser client | Python 3.9+ standard library server + SQLite + responsive browser PWA frontend. No Node, no pip packages, no compiler needed. Optional Dockerfile for container hosts (untested here). |
| Printable/visual assets (SVG/HTML) | Any modern browser or vector/office tool | Standard SVG/HTML/CSS; view in browser or import into common design/office apps. |
| Plain text/docs | Any OS/device | Markdown UTF-8; readable in GitHub or any text editor. |

## Device × product support matrix

| Platform / device | XLSX workbooks | Template packs | Full-stack apps (browser client) | Full-stack apps (host/server) | Notes |
|---|---|---|---|---|---|
| Windows 10/11 | ✅ Excel / LibreOffice / Excel web | ✅ | ✅ Chrome, Edge, Firefox | ✅ Python 3.9+ | Use `start.bat` or `py -3 server.py` |
| macOS | ✅ Excel / Numbers / LibreOffice | ✅ | ✅ Safari, Chrome, Firefox | ✅ Python 3.9+ | Use `start.sh` or `python3 server.py` |
| Linux / WSL | ✅ LibreOffice / Excel web | ✅ | ✅ Chrome, Chromium, Firefox | ✅ Python 3.9+ (usually preinstalled) | Use `start.sh` |
| ChromeOS | ✅ Google Sheets / Excel web | ✅ | ✅ Chrome | ⚠️ local host requires Linux container/Crostini | Hosted/container deployment is the cleaner choice later |
| iOS / iPadOS (iPhone, iPad) | ✅ Excel mobile / Google Sheets / Numbers | ✅ Files/zip apps | ✅ Safari / Chrome | ❌ not as a server target (Python apps like Pythonista are optional host experiments only) | Use a computer/container as host and browse from iPhone/iPad over trusted LAN, or deploy to a host later |
| Android (phone/tablet) | ✅ Excel mobile / Google Sheets | ✅ Files/zip apps | ✅ Chrome / Firefox | ❌ not as a server target | Same browser-client model as iOS |
| Legacy/unsupported | ❌ IE, very old Office/OS | ✅ plain text if unzipped | ❌ old browsers | ❌ Python <3.9 | Documented as unsupported |

Legend: ✅ supported/testable target; ⚠️ possible with extra setup; ❌ not a target.

## Browser support

- **Target:** current Safari (iOS/iPadOS/macOS), Chrome/Chromium, Microsoft Edge, Firefox — desktop and mobile.
- **Uses:** standard `fetch`, CSS grid/flexbox, CSS custom properties, `<input type="date">`, service worker (optional progressive enhancement), `prefers-color-scheme`.
- **PWA install:** best in Chromium browsers; iOS Safari uses Share → Add to Home Screen; Firefox desktop support varies. The app works without installation.
- **No dependency on:** Node/npm, React/Vue build chains, external CDNs, web fonts, analytics or telemetry. Works offline for static assets; data actions require the local server.
- **Not supported:** Internet Explorer and legacy pre-ES6 browsers.

## Workbook compatibility notes

- Format: `.xlsx` (Office Open XML), no macros (`.xlsm`/VBA), no external workbook links, no ActiveX or add-ins.
- Tested structurally with openpyxl / OOXML inspection and ZIP integrity checks — **not yet opened in native Microsoft Excel / LibreOffice / Google Sheets / Apple Numbers on every platform**. Verify formulas and formatting in your target app before selling.
- Common compatibility care points:
  - `YEARFRAC`/`TODAY` formulas and date formats may recalculate differently in Numbers/Google Sheets; check.
  - Dropdown data validation uses standard list validation; confirm in target app.
  - Yellow input / blue output fills are styling only; if a tool strips fills the formulas still work.
  - If a spreadsheet app cannot open `.xlsx`, a future export should provide CSV templates; the user can also open `.xlsx` in Excel web/Google Sheets.
  - Do not enable macros or paste untrusted external links.
- Recommend buyers use Microsoft Excel, LibreOffice Calc or Google Sheets; Apple Numbers supports basic `.xlsx` import but may adjust formulas.
- ZIP packs: use the OS built-in unzip/Files app or any standard ZIP tool.

## Full-stack app runtime notes

- **Host requirements:** Python 3.9 or newer. No third-party packages. The app uses only `http.server`, `sqlite3`, `json`, `csv`, `pathlib`, `urllib.parse`, `datetime`, `argparse`.
- **Data storage:** one SQLite file, default `app/data/contractor.db` or `app/data/invoices.db`; override with `APP_DB=/path/to/file.db`.
- **Networking:** binds `127.0.0.1` by default (local only). Use `--host 0.0.0.0` only on trusted LAN. For public deployment, put behind HTTPS reverse proxy and add authentication, rate limiting, backups and security review first.
- **Launchers:** `start.sh` (macOS/Linux/WSL), `start.bat` (Windows), direct `python3 server.py`. Dockerfile is an optional blueprint and is not built/tested in this environment.
- **Data portability:** Export JSON button downloads all tables; SQLite file is directly copyable across OSes; backup by stopping the app and copying the `.db` file.
- **Offline:** static PWA shell is cached; data operations need the server. No offline write-sync queue yet (future improvement).
- **Accessibility:** semantic labels, form fields, keyboard-usable buttons, responsive font sizes, dark mode. Full WCAG audit not yet done.
- **Localisation:** English only for now; date/number formats use ISO dates and plain decimals/£; localisation is a future improvement.
- **Testing status:** DB-layer tests pass on this device (2 tests per app). HTTP/browser routes and native Excel compatibility remain to be tested on a regular computer/phone before commercial release.

## Readiness checklist for every new product

- [ ] Format is open/standard and documented.
- [ ] No OS-specific dependency, macro, external link or proprietary runtime required.
- [ ] Works on at least one path for Windows, macOS, Linux, iOS/iPadOS and Android (native app, browser, or exported open file).
- [ ] Responsive layout tested at 360 px phone width and desktop width.
- [ ] Keyboard/focus, labels and readable contrast checked.
- [ ] Data export/backup path documented.
- [ ] Clear support matrix and known limitations in the product README.
- [ ] If full-stack: host requirements, default localhost binding, security warnings and deployment choices documented.
