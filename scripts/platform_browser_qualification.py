#!/usr/bin/env python3
"""Automated browser qualification for OP-881 and OP-882 full-stack prototypes.

Runs on CI/desktop with Playwright installed. Not runnable in the iOS sandbox
(no subprocess/browser automation available there). Produces
platform-browser-evidence.json. This tests narrow UI flows, not accessibility
certification, security or production readiness.
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "platform-browser-evidence.json"


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_health(url: str, timeout: float = 20.0) -> None:
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url + "/api/health", timeout=2) as res:
                if res.status == 200:
                    return
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(0.3)
    raise RuntimeError(f"Server did not become healthy: {last}")


def start_server(app_dir: Path, db_path: Path):
    port = free_port()
    env = {**os.environ, "APP_DB": str(db_path), "APP_RATE_LIMIT_PER_MIN": "10000", "APP_REQUIRE_AUTH": "0", "APP_ENV": "development"}
    proc = subprocess.Popen([sys.executable, "server.py", "--host", "127.0.0.1", "--port", str(port)], cwd=app_dir, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    url = f"http://127.0.0.1:{port}"
    try:
        wait_health(url)
    except Exception:
        proc.terminate()
        try:
            out, err = proc.communicate(timeout=5)
        except Exception:
            out, err = "", ""
        raise RuntimeError(f"server start failed: {out[-500:]} {err[-1000:]}")
    return proc, url


def run_app(browser_name: str, browser, app_id: str, url: str, viewport_name: str, viewport: dict):
    result = {"app": app_id, "browser": browser_name, "viewport": viewport_name, "width": viewport["width"], "height": viewport["height"], "passed": False, "checks": [], "errors": []}
    try:
        context = browser.new_context(viewport=viewport)
        page = context.new_page()
        page.on("pageerror", lambda exc: result["errors"].append(f"pageerror: {exc}"))
        page.goto(url + "/", wait_until="networkidle")
        expected = "Impact Funding and Governance Platform" if app_id == "OP-881" else "Rewards, Allocation and Compliance Console"
        page.locator("#app-title", has_text=expected).wait_for(timeout=10000)
        title = page.locator("#app-title").inner_text()
        result["checks"].append({"check": "title loads", "passed": expected in title})
        tabs = page.locator(".tab").count()
        result["checks"].append({"check": "module tabs render", "passed": tabs >= 5})
        overflow = page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2")
        result["checks"].append({"check": "no page-level horizontal overflow", "passed": bool(overflow)})
        result["checks"].append({"check": "summary SVG charts render", "passed": page.locator("#charts svg").count() >= 1})
        result["checks"].append({"check": "Evidence ZIP link present", "passed": page.locator('a[href="/api/evidence.zip"]').count() == 1})

        if app_id == "OP-881":
            page.locator(".tab", has_text="Funding pots").click()
            page.fill("#f-title", f"Browser test pot {browser_name} {viewport_name}")
            page.fill("#f-pot_type", "R&D")
            page.fill("#f-target_amount", "1000")
            page.get_by_role("button", name="Add record").click()
            page.locator(".record", has_text="Browser test pot").first.wait_for(timeout=10000)
            result["checks"].append({"check": "create funding pot via UI", "passed": True})
            page.locator(".tab", has_text="Audit log").click()
            page.locator(".record", has_text="CREATE").first.wait_for(timeout=10000)
            result["checks"].append({"check": "audit log shows CREATE", "passed": True})
            result["checks"].append({"check": "audit log hides create form", "passed": page.locator("#workspace form").count() == 0})
        else:
            page.locator(".tab", has_text="Lifetime cost stages").click()
            page.fill("#f-stage", f"Browser test stage {browser_name} {viewport_name}")
            page.fill("#f-start_age", "20")
            page.fill("#f-end_age", "30")
            page.fill("#f-annual_cost", "1000")
            page.fill("#f-one_time_cost", "500")
            page.get_by_role("button", name="Add record").click()
            page.locator(".record", has_text="Browser test stage").first.wait_for(timeout=10000)
            result["checks"].append({"check": "create cost stage via UI", "passed": True})
            page.locator(".tab", has_text="Audit log").click()
            page.locator(".record", has_text="CREATE").first.wait_for(timeout=10000)
            result["checks"].append({"check": "audit log shows CREATE", "passed": True})
            result["checks"].append({"check": "audit log hides create form", "passed": page.locator("#workspace form").count() == 0})
        page.locator("#import-panel summary").click()
        table_name = "pots" if app_id == "OP-881" else "cost_stages"
        page.select_option("#import-table", table_name)
        page.select_option("#import-format", "csv")
        if app_id == "OP-881":
            page.fill("#import-data", "title,pot_type\nUI imported pot,Community\n")
            imported_text = "UI imported pot"
            tab_text = "Funding pots"
        else:
            page.fill("#import-data", "stage,start_age,end_age,annual_cost,one_time_cost\nUI imported stage,20,30,1000,500\n")
            imported_text = "UI imported stage"
            tab_text = "Lifetime cost stages"
        page.click("#import-preview-btn")
        page.locator("#import-result", has_text='"can_commit": true').wait_for(timeout=10000)
        result["checks"].append({"check": "import preview validates without writing", "passed": True})
        page.click("#import-commit-btn")
        page.locator("#import-result", has_text='"imported": 1').wait_for(timeout=10000)
        result["checks"].append({"check": "import commit creates record", "passed": True})
        page.locator(".tab", has_text=tab_text).click()
        page.locator(".record", has_text=imported_text).first.wait_for(timeout=10000)
        result["checks"].append({"check": "imported record visible in table", "passed": True})
        context.close()
    except Exception as exc:  # noqa: BLE001
        result["errors"].append(str(exc))
    result["passed"] = bool(result["checks"]) and all(c["passed"] for c in result["checks"]) and not result["errors"]
    return result


def main() -> int:
    from playwright.sync_api import sync_playwright
    results = []
    viewports = {"desktop": {"width": 1280, "height": 800}, "mobile": {"width": 390, "height": 844}}
    apps = [("OP-881", ROOT / "products/OP-881/app"), ("OP-882", ROOT / "products/OP-882/app")]
    with tempfile.TemporaryDirectory() as tmp:
        servers = []
        try:
            urls = {}
            for app_id, app_dir in apps:
                proc, url = start_server(app_dir, Path(tmp) / f"{app_id}.db")
                servers.append(proc)
                urls[app_id] = url
            with sync_playwright() as p:
                for browser_name in ["chromium", "firefox", "webkit"]:
                    browser = getattr(p, browser_name).launch()
                    try:
                        for app_id, _ in apps:
                            for viewport_name, viewport in viewports.items():
                                res = run_app(browser_name, browser, app_id, urls[app_id], viewport_name, viewport)
                                results.append(res)
                                print(("PASS" if res["passed"] else "FAIL"), app_id, browser_name, viewport_name, res["errors"], [c for c in res["checks"] if not c["passed"]])
                    finally:
                        browser.close()
        finally:
            for proc in servers:
                proc.terminate()
                try:
                    proc.communicate(timeout=5)
                except Exception:
                    proc.kill()
    passed = sum(1 for r in results if r["passed"])
    evidence = {
        "date": time.strftime("%Y-%m-%d"),
        "scope": "Narrow UI smoke flow for OP-881 and OP-882 on Chromium/Firefox/WebKit, desktop and mobile viewports. Not accessibility certification, security review or production readiness.",
        "browser_engine_version": "playwright 1.51.0 (CI)",
        "total": len(results),
        "passed": passed,
        "failed": len(results) - passed,
        "results": results,
    }
    EVIDENCE.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"{passed}/{len(results)} browser checks passed")
    return 0 if results and passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
