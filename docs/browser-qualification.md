# Browser qualification — OP-881 and OP-882

**Run:** 2026-12-30, GitHub Actions `Platform browser qualification - CSP safe` (Ubuntu 24.04, Playwright 1.51.0).  
**Evidence:** `platform-browser-evidence.json` — **12/12 checks passed, 0 failed**.

## Scope tested
For both **OP-881 Impact Funding and Governance Platform** and **OP-882 Rewards, Allocation and Compliance Console**:
- Chromium, Firefox and WebKit
- Desktop viewport 1280×800 and mobile 390×844
- App title and module tabs render
- No page-level horizontal overflow
- Create a record through the form (pot for OP-881; cost stage for OP-882)
- Open the audit log, confirm `CREATE` appears and the create form is hidden for the read-only audit table
- Confirm summary SVG charts render and the Evidence ZIP link is present
- Open the Import JSON / CSV panel, preview valid CSV without writing, commit one record and confirm it appears in the module table

## Files and commands
- `scripts/platform_browser_qualification.py` — Playwright flow definition
- `scripts/platform_browser_qualification_runner.py` — CSP-safe wrapper (Playwright's string `wait_for_function` is blocked by the strict CSP; wrapper uses locator waits and fails if any unpatched wait remains)
- `.github/workflows/platform-browser-csp-safe.yml` — CI workflow
- `.github/workflows/platform-browser-qualification.yml` removed after CSP-blocked run

## Important limits
- Narrow smoke-flow evidence only: **not** accessibility certification, security review, penetration test, cross-device native testing or production readiness.
- Does not test authentication/TLS, restore CLI, concurrent use, real data, legal/compliance or customer acceptance.
- Tests run against synthetic temp databases in the CI sandbox.
- CSP intentionally blocks eval-based waits; production CSP remains strict. The wrapper exists only for the test harness, not the app.
- Playwright 1.51.0 does not support Ubuntu 26.04; CI is pinned to `ubuntu-24.04`.
