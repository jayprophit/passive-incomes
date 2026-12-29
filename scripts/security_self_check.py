#!/usr/bin/env python3
"""Offline baseline security self-check (not an external audit/pen test)."""
from __future__ import annotations
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATTERNS = {
    "private_key_pem": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "nostr_secret": re.compile(r"\bnsec1[0-9a-z]{20,}\b"),
    "extended_private_key": re.compile(r"\bxprv[0-9A-Za-z]{50,}\b"),
    "aws_access_key_like": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "github_token_like": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
}
SKIP_DIRS = {".git", "build-out", "__pycache__", ".tmp-test", "bundle", ".sync"}
APPS = ["OP-043", "OP-045", "OP-803", "OP-804", "OP-816", "OP-819", "OP-828"]

def main():
    findings = []
    for p in ROOT.rglob("*"):
        if not p.is_file() or any(part in SKIP_DIRS for part in p.parts): continue
        if p.suffix.lower() not in (".py", ".js", ".json", ".md", ".yml", ".yaml", ".html", ".txt", ".csv", ".sh", ".bat", ".cff"): continue
        if p.stat().st_size > 2_000_000: continue
        try: text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError: continue
        for name, rx in PATTERNS.items():
            if rx.search(text):
                findings.append({"path": str(p.relative_to(ROOT)), "pattern": name})
    app_checks = {}
    for op in APPS:
        base = ROOT / "products" / op
        if op == "OP-819":
            import zipfile, io
            zpath = next(base.glob("*.zip"))
            with zipfile.ZipFile(zpath) as z:
                names = z.namelist()
                srv = z.read("op-819-dataset-api-starter/api/server.py").decode()
                prod = z.read("op-819-dataset-api-starter/api/production.py").decode()
        else:
            srv = (base / "app" / "server.py").read_text(encoding="utf-8")
            prod = (base / "app" / "production.py").read_text(encoding="utf-8")
        app_checks[op] = {
            "optional_auth": "check_auth" in prod and "_guard" in srv,
            "security_headers": "Content-Security-Policy" in prod and "SECURITY_HEADERS" in srv,
            "rate_limit": "rate_limit_ok" in prod and "rate_limit_ok" in srv,
            "startup_validation": "validate_startup" in prod and "validate_startup" in srv,
            "restore_cli": (op == "OP-819") or ((base / "app" / "restore.py").exists()),
        }
    failed_apps = [op for op, c in app_checks.items() if not all(v for k, v in c.items() if k != "restore_cli")]
    report = {
        "date": "2026-12-29",
        "scope": "Offline static baseline scan + hardened app feature presence. NOT an external penetration test, vulnerability assessment or certification.",
        "secret_pattern_findings": findings,
        "hardened_app_checks": app_checks,
        "blockers": [f"secret-like pattern {f['pattern']} in {f['path']}" for f in findings] + [f"hardening feature missing in {op}" for op in failed_apps],
        "result": "PASS_BASELINE" if not findings and not failed_apps else "FAIL",
    }
    (ROOT / "quality/security-self-check.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"findings": len(findings), "apps_checked": len(APPS), "result": report["result"], "blockers": report["blockers"]}, indent=2))
    return 0 if report["result"] == "PASS_BASELINE" else 1

if __name__ == "__main__":
    raise SystemExit(main())
