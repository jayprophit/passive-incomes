# Native browser qualification of the offline pilot offers

`scripts/qualify_pilot_browser.mjs` requires a functioning Chrome/Chromium binary and Node 22+ with the native WebSocket API. It uses a disposable local Chrome profile and Chrome DevTools Protocol, without third-party dependencies, page source modification or external requests. The original preview page and the OP-092 and OP-794 package HTML are used byte-for-byte.

```bash
node scripts/qualify_pilot_browser.mjs --output /tmp/pilot-browser-report.json
```

The qualification covers actual 320, 390, 768 and 1280 CSS-pixel viewport widths; horizontal overflow, keyboard activation of filters and navigation, search inputs and live status, all eight Chrome download events and resulting bytes against the pinned hashes and sizes, page-originated HTTP(S) requests and uncaught JavaScript errors. It is not a full visual/accessibility audit, browser matrix, mobile OS test, customer interaction or actual purchase.

A local Chromium executable wrapper was present but failed to launch because its underlying browser binary was missing. No successful native browser claim is made for that local attempt. Hosted portfolio-validation CI is configured to execute the actual qualification, fail on any failed check and preserve the machine-readable report. The first hosted run [52472781175](https://github.com/jayprophit/passive-incomes/actions/runs/52472781175) passed the existing portfolio tests, but the new browser harness did not activate three filters and did not observe a native download event. The second hosted run [52473352135](https://github.com/jayprophit/passive-incomes/actions/runs/52473352135) confirmed all four keyboard filters and viewport checks passed, but Chrome emitted a download-start event without the expected Browser-domain progress event. The subsequent harness checks both event domains and requires a new complete exact-byte file in the isolated download directory; it never substitutes a local copy. Retain both failed runs and verify the corrected download handling before claiming success. Use fresh hosted logs and artifact for the tested revision and results; do not infer a pass from this document.
