# Native browser qualification of the offline pilot offers

`scripts/qualify_pilot_browser.mjs` requires a functioning Chrome/Chromium binary and Node 22+ with the native WebSocket API. It uses a disposable local Chrome profile and Chrome DevTools Protocol, without third-party dependencies, page source modification or external requests. The original preview page and the OP-092 and OP-794 package HTML are used byte-for-byte.

```bash
node scripts/qualify_pilot_browser.mjs --output /tmp/pilot-browser-report.json
```

The qualification covers actual 320, 390, 768 and 1280 CSS-pixel viewport widths; horizontal overflow, keyboard activation of filters and navigation, search inputs and live status, all eight Chrome download events and resulting bytes against the pinned hashes and sizes, page-originated HTTP(S) requests and uncaught JavaScript errors. It is not a full visual/accessibility audit, browser matrix, mobile OS test, customer interaction or actual purchase.

A local Chromium executable wrapper was present but failed to launch because its underlying browser binary was missing. No successful native browser claim is made for that local attempt. Hosted portfolio-validation CI is configured to execute the actual qualification, fail on any failed check and preserve the machine-readable report. Use the hosted logs and report artifact for the tested revision and results; do not infer a pass from this document.
