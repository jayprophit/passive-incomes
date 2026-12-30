#!/usr/bin/env python3
"""CSP-safe wrapper: patches wait_for_function calls to locator waits then runs the qualification script."""
from pathlib import Path
p = Path(__file__).with_name("platform_browser_qualification.py")
s = p.read_text(encoding="utf-8")
old_title = '''        page.wait_for_function("document.getElementById('app-title').textContent.length > 5", timeout=10000)
        title = page.locator("#app-title").inner_text()
        expected = "Impact Funding and Governance Platform" if app_id == "OP-881" else "Rewards, Allocation and Compliance Console"'''
new_title = '''        expected = "Impact Funding and Governance Platform" if app_id == "OP-881" else "Rewards, Allocation and Compliance Console"
        page.locator("#app-title", has_text=expected).wait_for(timeout=10000)
        title = page.locator("#app-title").inner_text()'''
s = s.replace(old_title, new_title)
s = s.replace('page.wait_for_function("document.body.innerText.includes(\'Browser test pot\')", timeout=10000)', 'page.locator(".record", has_text="Browser test pot").first.wait_for(timeout=10000)')
s = s.replace('page.wait_for_function("document.body.innerText.includes(\'Browser test stage\')", timeout=10000)', 'page.locator(".record", has_text="Browser test stage").first.wait_for(timeout=10000)')
s = s.replace('page.wait_for_function("document.body.innerText.includes(\'CREATE\')", timeout=10000)', 'page.locator(".record", has_text="CREATE").first.wait_for(timeout=10000)')
if "wait_for_function" in s:
    raise SystemExit("Unpatched wait_for_function remains")
exec(compile(s, str(p), "exec"), {"__name__": "__main__", "__file__": str(p)})
