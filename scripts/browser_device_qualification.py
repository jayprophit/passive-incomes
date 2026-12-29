"""Exercise packaged PWAs in real browser engines; device profiles are emulated."""
import json
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path.cwd()
CASES = {"OP-043": 8081, "OP-045": 8080}
results = []
with sync_playwright() as p:
    for product, port in CASES.items():
        with tempfile.TemporaryDirectory() as tmp:
            archives = list((ROOT / "products" / product).glob("*.zip"))
            if len(archives) != 1:
                raise RuntimeError(f"{product}: expected one package")
            with zipfile.ZipFile(archives[0]) as z:
                z.extractall(tmp)
            servers = list(Path(tmp).rglob("server.py"))
            if len(servers) != 1:
                raise RuntimeError(f"{product}: expected one server")
            server = servers[0]
            url = f"http://127.0.0.1:{port}"
            import os
            proc = subprocess.Popen([sys.executable, str(server), "--port", str(port)], cwd=server.parent, env={**os.environ, "APP_RATE_LIMIT_PER_MIN": "10000"})
            try:
                for _ in range(60):
                    if proc.poll() is not None:
                        raise RuntimeError("Server exited before readiness")
                    try:
                        with urllib.request.urlopen(url, timeout=1) as response:
                            if response.status == 200:
                                break
                    except OSError:
                        time.sleep(.5)
                else:
                    raise RuntimeError("Server not ready")
                for engine in ("chromium", "firefox", "webkit"):
                    browser = getattr(p, engine).launch()
                    try:
                        for name, width, height, touch in [
                            ("desktop", 1440, 900, False),
                            ("phone", 390, 844, True),
                            ("tablet", 768, 1024, True),
                            ("tablet-landscape", 1024, 768, True),
                            ("small-phone", 320, 640, True),
                            ("large-display", 1920, 1080, False),
                        ]:
                            row = dict(product=product, engine=engine, profile=name, width=width, height=height, passed=False)
                            context = browser.new_context(viewport={"width":width,"height":height}, has_touch=touch)
                            try:
                                page = context.new_page()
                                errors = []
                                page.on("pageerror", lambda error: errors.append(str(error)))
                                response = page.goto(url, wait_until="networkidle")
                                if not response or response.status != 200:
                                    raise AssertionError("HTTP navigation failed")
                                metrics = page.evaluate("() => ({width:document.documentElement.clientWidth, scroll:document.documentElement.scrollWidth, text:document.body.innerText.trim().length})")
                                row.update(metrics=metrics, errors=errors)
                                if metrics["scroll"] > metrics["width"] + 1 or not metrics["text"] or errors:
                                    raise AssertionError("Overflow, empty UI or script error")
                                row["passed"] = True
                            except Exception as exc:
                                row["error"] = str(exc)
                            finally:
                                context.close()
                                results.append(row)
                    finally:
                        browser.close()
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
report = {"scope":"Browser navigation, visible content, script errors and viewport overflow; not physical devices or full business workflows", "results":results}
(ROOT / "browser-device-evidence.json").write_text(json.dumps(report, indent=2))
if len(results) != 36 or not all(row["passed"] for row in results):
    sys.exit(1)
