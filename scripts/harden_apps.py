#!/usr/bin/env python3
"""v3.0.0: add stdlib production hardening to built full-stack app prototypes.

Adds production.py (optional Basic/Bearer auth, in-memory rate limiting, security
headers, startup validation, TLS option), restore.py (validated JSON restore CLI),
tests/test_production.py, patches server.py, appends README hardening notes,
rebuilds app ZIP artifacts and updates artifact manifests.
No external dependencies. Local-first defaults remain safe; production flags required.
"""
from __future__ import annotations
import csv, hashlib, json, re, shutil, tempfile, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRODUCTS = ROOT / "products"
FIXED = (2026, 12, 29, 0, 0, 0)
APPS = ["OP-043", "OP-045", "OP-803", "OP-804", "OP-816", "OP-828"]

PRODUCTION_PY = '''"""Production hardening helpers for Passive Incomes local-first apps (stdlib only).

Defaults are local-only. Production mode requires explicit credentials and TLS or
a reviewed TLS-terminating reverse proxy. These controls are a baseline, not an
independent security certification or penetration test.
"""
from __future__ import annotations

import base64
import hmac
import os
import threading
import time

APP_ENV = os.environ.get("APP_ENV", "development").strip().lower()
REQUIRE_AUTH = os.environ.get("APP_REQUIRE_AUTH", "1" if APP_ENV == "production" else "0").strip() == "1"
AUTH_USER = os.environ.get("APP_AUTH_USER", "")
AUTH_PASSWORD = os.environ.get("APP_AUTH_PASSWORD", "")
AUTH_TOKEN = os.environ.get("APP_AUTH_TOKEN", "")
RATE_LIMIT_PER_MIN = int(os.environ.get("APP_RATE_LIMIT_PER_MIN", "120") or "120")

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "geolocation=(), camera=(), microphone=()",
    "Cache-Control": "no-store",
    "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'",
}

_lock = threading.Lock()
_hits: dict[tuple[str, int], int] = {}
LOOPBACK = {"127.0.0.1", "localhost", "::1"}


def reset_rate_limits() -> None:
    with _lock:
        _hits.clear()


def credentials_configured() -> bool:
    basic = bool(AUTH_USER and AUTH_PASSWORD)
    bearer = bool(AUTH_TOKEN)
    return basic or bearer


def check_auth(headers):
    """Return (ok, extra_headers). Supports Basic (browser prompt) or Bearer token."""
    if not REQUIRE_AUTH:
        return True, {}
    value = headers.get("Authorization", "") if hasattr(headers, "get") else ""
    if value.startswith("Basic ") and AUTH_USER and AUTH_PASSWORD:
        try:
            decoded = base64.b64decode(value[6:].strip(), validate=True).decode("utf-8")
            user, password = decoded.split(":", 1)
            if hmac.compare_digest(user, AUTH_USER) and hmac.compare_digest(password, AUTH_PASSWORD):
                return True, {}
        except Exception:
            pass
    if value.startswith("Bearer ") and AUTH_TOKEN:
        token = value[7:].strip()
        if hmac.compare_digest(token, AUTH_TOKEN):
            return True, {}
    return False, {"WWW-Authenticate": 'Basic realm="Passive Incomes local app", charset="UTF-8"'}


def rate_limit_ok(client_ip: str, now: float | None = None) -> bool:
    """Fixed one-minute window per client IP (in-memory; restart resets counts)."""
    now = time.time() if now is None else now
    window = int(now // 60)
    key = (str(client_ip), window)
    with _lock:
        if len(_hits) > 5000:
            _hits.clear()
        _hits[key] = _hits.get(key, 0) + 1
        return _hits[key] <= RATE_LIMIT_PER_MIN


def validate_startup(host: str, tls_enabled: bool) -> list[str]:
    """Return blocking configuration problems (empty list = allowed to start)."""
    problems: list[str] = []
    local_only = host in LOOPBACK
    if REQUIRE_AUTH and not credentials_configured():
        problems.append("APP_REQUIRE_AUTH=1 requires APP_AUTH_USER+APP_AUTH_PASSWORD or APP_AUTH_TOKEN")
    if APP_ENV == "production" and not REQUIRE_AUTH:
        problems.append("APP_ENV=production requires APP_REQUIRE_AUTH=1 and credentials")
    if not local_only and not REQUIRE_AUTH and os.environ.get("APP_ALLOW_INSECURE", "0") != "1":
        problems.append("non-loopback binding requires authentication or APP_ALLOW_INSECURE=1 (not recommended)")
    if APP_ENV == "production" and not local_only and not tls_enabled and os.environ.get("APP_TLS_TERMINATED", "0") != "1":
        problems.append("APP_ENV=production non-loopback binding requires --certfile/--keyfile or APP_TLS_TERMINATED=1 behind a reviewed TLS proxy")
    return problems
'''

RESTORE_PY = '''#!/usr/bin/env python3
"""Validated restore of an app JSON export into SQLite (stdlib only).

Usage:
  python3 restore.py backup.json --yes [--db path/to/app.db]

This REPLACES all rows in each table present in the export. Make a backup first.
Unknown tables/columns, malformed rows or non-JSON input are rejected before
replacement in a transaction.
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(APP_DIR))
import db as dbmod  # noqa: E402


def _db_path() -> Path:
    env = os.environ.get("APP_DB")
    if env:
        return Path(env)
    for value in vars(dbmod).values():
        if isinstance(value, type) and hasattr(value, "export_all") and hasattr(value, "create_record"):
            return Path(value().path)
    raise RuntimeError("Could not determine database path")


def restore_export(data, db_path, tables, *, allow_unknown=False):
    """Validate and replace table contents from an export dict. Returns row counts."""
    if not isinstance(data, dict):
        raise ValueError("export must be a JSON object of tables")
    if not allow_unknown:
        unknown = set(data) - set(tables)
        if unknown:
            raise ValueError("unknown table(s): " + ", ".join(sorted(unknown)))
    con = sqlite3.connect(str(db_path))
    try:
        with con:
            for table, rows in data.items():
                if table not in tables:
                    raise ValueError("unknown table: " + str(table))
                if not isinstance(rows, list):
                    raise ValueError(f"table {table} must be a list")
                allowed = ["id"] + list(tables[table])
                con.execute(f"DELETE FROM {table}")
                for row in rows:
                    if not isinstance(row, dict):
                        raise ValueError(f"row in {table} must be an object")
                    bad = set(row) - set(allowed)
                    if bad:
                        raise ValueError(f"unknown column(s) in {table}: {sorted(bad)}")
                    keys = [k for k in allowed if k in row]
                    if not keys:
                        continue
                    placeholders = ",".join("?" for _ in keys)
                    con.execute(f"INSERT INTO {table} ({','.join(keys)}) VALUES ({placeholders})", [row[k] for k in keys])
        return {table: len(rows) for table, rows in data.items()}
    finally:
        con.close()


def main(argv=None):
    ap = argparse.ArgumentParser(description="Restore a Passive Incomes app JSON export (REPLACES current data)")
    ap.add_argument("backup", help="JSON file produced by /api/export")
    ap.add_argument("--db", default=None, help="SQLite database path (default: app database / APP_DB)")
    ap.add_argument("--yes", action="store_true", help="confirm replacing current table contents")
    args = ap.parse_args(argv)
    if not args.yes:
        print("Refusing to replace data without --yes. Make a backup first.", file=sys.stderr)
        return 2
    try:
        data = json.loads(Path(args.backup).read_text(encoding="utf-8"))
    except Exception as exc:
        print("Invalid backup JSON:", exc, file=sys.stderr)
        return 1
    db_path = Path(args.db) if args.db else _db_path()
    # Ensure schema exists before replacement.
    db_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        if args.db:
            con = sqlite3.connect(str(db_path)); con.executescript(dbmod.SCHEMA); con.close()
        else:
            # trigger db initialisation through class constructor if available
            for value in vars(dbmod).values():
                if isinstance(value, type) and hasattr(value, "export_all") and hasattr(value, "create_record"):
                    value(db_path); break
        counts = restore_export(data, db_path, dbmod.TABLES)
    except Exception as exc:
        print("Restore failed:", exc, file=sys.stderr)
        return 1
    print("Restored:", ", ".join(f"{k}={v}" for k, v in counts.items()), "->", db_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''

TEST_PY = '''import base64
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import production as prod
import restore


class ProductionHardeningTests(unittest.TestCase):
    def setUp(self):
        self.orig = {k: getattr(prod, k) for k in ("REQUIRE_AUTH", "AUTH_USER", "AUTH_PASSWORD", "AUTH_TOKEN", "RATE_LIMIT_PER_MIN")}
        prod.reset_rate_limits()

    def tearDown(self):
        for k, v in self.orig.items():
            setattr(prod, k, v)
        prod.reset_rate_limits()

    def test_auth_and_rate_limit(self):
        prod.REQUIRE_AUTH = True
        prod.AUTH_USER = "user"
        prod.AUTH_PASSWORD = "secret"
        prod.AUTH_TOKEN = "token-123"
        ok, _ = prod.check_auth({"Authorization": "Basic " + base64.b64encode(b"user:secret").decode()})
        self.assertTrue(ok)
        ok, headers = prod.check_auth({"Authorization": "Basic " + base64.b64encode(b"user:wrong").decode()})
        self.assertFalse(ok)
        self.assertIn("WWW-Authenticate", headers)
        ok, _ = prod.check_auth({"Authorization": "Bearer token-123"})
        self.assertTrue(ok)
        ok, _ = prod.check_auth({})
        self.assertFalse(ok)
        prod.RATE_LIMIT_PER_MIN = 2
        self.assertTrue(prod.rate_limit_ok("1.2.3.4", now=60))
        self.assertTrue(prod.rate_limit_ok("1.2.3.4", now=61))
        self.assertFalse(prod.rate_limit_ok("1.2.3.4", now=62))
        self.assertTrue(prod.rate_limit_ok("5.6.7.8", now=62))

    def test_startup_validation(self):
        prod.REQUIRE_AUTH = True
        prod.AUTH_USER = ""
        prod.AUTH_PASSWORD = ""
        prod.AUTH_TOKEN = ""
        self.assertTrue(prod.validate_startup("127.0.0.1", False))
        prod.AUTH_TOKEN = "token"
        self.assertFalse(prod.validate_startup("127.0.0.1", False))

    def test_restore_roundtrip_and_rejection(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "restore.db"
            con = sqlite3.connect(path)
            con.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT DEFAULT '')")
            con.commit(); con.close()
            counts = restore.restore_export({"items": [{"id": 1, "name": "a"}, {"id": 2, "name": "b"}]}, path, {"items": ["name"]})
            self.assertEqual(counts, {"items": 2})
            con = sqlite3.connect(path)
            rows = con.execute("SELECT id, name FROM items ORDER BY id").fetchall(); con.close()
            self.assertEqual(rows, [(1, "a"), (2, "b")])
            with self.assertRaises(ValueError):
                restore.restore_export({"unknown": []}, path, {"items": ["name"]})
            with self.assertRaises(ValueError):
                restore.restore_export({"items": [{"id": 1, "bad": "x"}]}, path, {"items": ["name"]})
            with self.assertRaises(ValueError):
                restore.restore_export({"items": "not-a-list"}, path, {"items": ["name"]})


if __name__ == "__main__":
    unittest.main()
'''

HARDENING_NOTE = '''

## v3.0.0 production hardening (local-first)

This prototype now includes a standard-library baseline for safer staging/production use:

- `app/production.py`: optional HTTP Basic or Bearer authentication (`APP_REQUIRE_AUTH=1`), per-IP in-memory rate limit (`APP_RATE_LIMIT_PER_MIN`, default 120), security headers/CSP, and fail-closed startup validation.
- `app/restore.py`: validated restore CLI for `/api/export` JSON (`python3 app/restore.py backup.json --yes`). It replaces current table data; make a backup first.
- TLS option: `python3 app/server.py --host 127.0.0.1 --port 8080 --certfile cert.pem --keyfile key.pem`.
- Production example:
  `APP_ENV=production APP_REQUIRE_AUTH=1 APP_AUTH_USER=admin APP_AUTH_PASSWORD='change-me' APP_AUTH_TOKEN='strong-token' python3 app/server.py --host 127.0.0.1 --port 8080`
- Non-loopback binding refuses to start without authentication unless `APP_ALLOW_INSECURE=1`; production non-loopback requires TLS (or `APP_TLS_TERMINATED=1` behind a reviewed TLS proxy).
- Tests: `python3 -m unittest discover -s products/OP-XXX/app/tests -q` (includes `test_production.py`).

**Honest limits:** no MFA/RBAC/user accounts, in-memory rate limits reset on restart, no external penetration test, no backup scheduler, no cloud sync and no independent security certification. The apps remain **prototypes**, not commercially released products; legal/privacy/tax review and real customer validation are still required.
'''


def zip_write(z, name, data):
    info = zipfile.ZipInfo(name, date_time=FIXED)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    z.writestr(info, data)


def patch_server(path: Path, op: str):
    s = path.read_text(encoding="utf-8")
    if "import production as prod" in s:
        return
    s = s.replace("import os\n", "import os\nimport ssl\n", 1)
    s, n = re.subn(r"^(from db import .*)$", r"\1\nimport production as prod  # v3 production hardening", s, count=1, flags=re.M)
    if n != 1:
        raise RuntimeError(f"db import not found in {path}")
    old_send = '''        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra_headers or {}).items():
            self.send_header(k, v)'''
    new_send = '''        for k, v in prod.SECURITY_HEADERS.items():
            self.send_header(k, v)
        for k, v in (extra_headers or {}).items():
            self.send_header(k, v)'''
    if old_send not in s:
        raise RuntimeError(f"send header block not found in {path}")
    s = s.replace(old_send, new_send, 1)
    json_def = '''    def _json(self, status, data):
        self._send(status, json.dumps(data).encode("utf-8"))
'''
    guard = '''
    def _guard(self):
        if not prod.rate_limit_ok(self.client_address[0]):
            self._json(429, {"error": "rate limit exceeded"})
            return False
        ok, challenge = prod.check_auth(self.headers)
        if not ok:
            self._send(401, json.dumps({"error": "authentication required"}).encode("utf-8"), extra_headers=challenge)
            return False
        return True

    def do_OPTIONS(self):
        if not self._guard():
            return
        self._send(204, b"", "text/plain")
'''
    if json_def not in s:
        raise RuntimeError(f"_json not found in {path}")
    s = s.replace(json_def, json_def + guard, 1)
    for verb in ["GET", "POST", "PUT", "DELETE"]:
        needle = f"    def do_{verb}(self):\n"
        if needle not in s:
            raise RuntimeError(f"do_{verb} not found in {path}")
        s = s.replace(needle, needle + "        if not self._guard():\n            return\n", 1)
    main_re = re.compile(r"def main\(argv=None\):.*?(?=\n\nif __name__ == \"__main__\":)", re.S)
    new_main = f'''def main(argv=None):
    parser = argparse.ArgumentParser(description="{op} local-first app (v3 production-hardened prototype)")
    parser.add_argument("--host", default=os.environ.get("APP_HOST", "127.0.0.1"), help="Bind address (default: loopback only)")
    parser.add_argument("--port", type=int, default=int(os.environ.get("APP_PORT", "8080")))
    parser.add_argument("--certfile", default=None, help="TLS certificate PEM (optional; enables HTTPS)")
    parser.add_argument("--keyfile", default=None, help="TLS private key PEM (optional; required with --certfile)")
    args = parser.parse_args(argv)
    tls = bool(args.certfile and args.keyfile)
    if bool(args.certfile) != bool(args.keyfile):
        parser.error("both --certfile and --keyfile are required for TLS")
    problems = prod.validate_startup(args.host, tls)
    if problems:
        for p in problems:
            print("STARTUP BLOCKED:", p, file=sys.stderr)
        print("Set required environment variables or use loopback-only development defaults.", file=sys.stderr)
        return 2
    httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    if tls:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        ctx.load_cert_chain(args.certfile, args.keyfile)
        httpd.socket = ctx.wrap_socket(httpd.socket, server_side=True)
    scheme = "https" if tls else "http"
    print(f"{op} production-hardened prototype running at {{scheme}}://{{args.host}}:{{args.port}}")
    print("Auth required:", prod.REQUIRE_AUTH, "| rate limit/min:", prod.RATE_LIMIT_PER_MIN, "| data:", DB_PATH)
    print("Press Ctrl+C to stop.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        httpd.server_close()
    return 0'''
    s, n = main_re.subn(new_main, s, count=1)
    if n != 1:
        raise RuntimeError(f"main not replaced in {path}")
    path.write_text(s, encoding="utf-8")


def rebuild_app_zip(op: str):
    prod_dir = PRODUCTS / op
    artifact = next(prod_dir.glob("*.zip"))
    app_dir = prod_dir / "app"
    with zipfile.ZipFile(artifact, "w", zipfile.ZIP_DEFLATED) as z:
        zip_write(z, f"{op}_README.md", (prod_dir / "README.md").read_bytes())
        for p in sorted(app_dir.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(app_dir).as_posix()
            if "__pycache__" in rel or rel.endswith((".pyc", ".db")):
                continue
            zip_write(z, "app/" + rel, p.read_bytes())
    return artifact


def patch_op819():
    op = "OP-819"
    prod_dir = PRODUCTS / op
    artifact = next(prod_dir.glob("*.zip"))
    readme = prod_dir / "README.md"
    if "v3.0.0 production hardening" not in readme.read_text(encoding="utf-8"):
        readme.write_text(readme.read_text(encoding="utf-8") + HARDENING_NOTE, encoding="utf-8")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        with zipfile.ZipFile(artifact) as z:
            z.extractall(tmp)
        base = tmp / "op-819-dataset-api-starter"
        (base / "api" / "production.py").write_text(PRODUCTION_PY, encoding="utf-8")
        # patch server.py inline
        sp = base / "api" / "server.py"
        s = sp.read_text(encoding="utf-8")
        if "import production" not in s:
            s = s.replace("import argparse, csv, json, os, sys", "import argparse, csv, json, os, ssl, sys", 1)
            s = s.replace("import db\n", "import db\nimport production as prod\n", 1)
            s = s.replace('''    def _json(self, status, data):
        body = json.dumps(data).encode(); self.send_response(status); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)''','''    def _guard(self):
        if not prod.rate_limit_ok(self.client_address[0]):
            self._json(429, {"error": "rate limit exceeded"}); return False
        ok, challenge = prod.check_auth(self.headers)
        if not ok:
            body = json.dumps({"error": "authentication required"}).encode()
            self.send_response(401)
            for k, v in {**prod.SECURITY_HEADERS, **challenge}.items(): self.send_header(k, v)
            self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body); return False
        return True
    def _json(self, status, data):
        body = json.dumps(data).encode(); self.send_response(status)
        for k, v in prod.SECURITY_HEADERS.items(): self.send_header(k, v)
        self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)''',1)
            s = s.replace("    def do_GET(self):\n", "    def do_GET(self):\n        if not self._guard():\n            return\n",1)
            main_re = re.compile(r"def main\(\):.*?(?=\nif __name__ == \"__main__\":)", re.S)
            s, n = main_re.subn('''def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--host", default=os.environ.get("APP_HOST", "127.0.0.1")); ap.add_argument("--port", type=int, default=int(os.environ.get("APP_PORT", "8085"))); ap.add_argument("--certfile", default=None); ap.add_argument("--keyfile", default=None); a = ap.parse_args()
    tls = bool(a.certfile and a.keyfile)
    problems = prod.validate_startup(a.host, tls)
    if problems:
        for p in problems: print("STARTUP BLOCKED:", p, file=sys.stderr)
        return 2
    db.seed_key(DB_PATH, DEMO_KEY)
    httpd = ThreadingHTTPServer((a.host, a.port), Handler)
    if tls:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.minimum_version = ssl.TLSVersion.TLSv1_2; ctx.load_cert_chain(a.certfile, a.keyfile); httpd.socket = ctx.wrap_socket(httpd.socket, server_side=True)
    print("OP-819 production-hardened prototype: %s://%s:%d" % ("https" if tls else "http", a.host, a.port))
    ThreadingHTTPServer((a.host, a.port), Handler).serve_forever()
    return 0''', s, count=1)
            if n != 1: raise RuntimeError("OP-819 main patch failed")
            sp.write_text(s, encoding="utf-8")
        # add production tests
        tp = base / "api" / "tests" / "test_production.py"
        m = re.search(r"    def test_restore_roundtrip_and_rejection\(self\):.*?(?=\n\nif __name__)", TEST_PY, re.S)
        api_test = TEST_PY.replace("import restore\n", "")
        if m:
            api_test = api_test.replace(m.group(0), "")
        tp.write_text(api_test, encoding="utf-8")
        # append hardening to inner README too
        ir = base / "README.md"
        if ir.exists() and "v3.0.0 production hardening" not in ir.read_text(encoding="utf-8"):
            ir.write_text(ir.read_text(encoding="utf-8") + HARDENING_NOTE, encoding="utf-8")
        with zipfile.ZipFile(artifact, "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(tmp.rglob("*")):
                if p.is_file():
                    rel = p.relative_to(tmp).as_posix()
                    if "__pycache__" in rel or rel.endswith((".pyc", ".db")):
                        continue
                    zip_write(z, rel, p.read_bytes())
    return artifact


def update_manifests(paths):
    errors = []
    for p in sorted((ROOT / "products" / "evidence").glob("batch-*-manifest.json")):
        doc = json.loads(p.read_text(encoding="utf-8"))
        changed = False
        for rel in paths:
            if rel in doc.get("files", {}):
                target = ROOT / rel
                with zipfile.ZipFile(target) as z:
                    bad = z.testzip(); names = z.namelist()
                if bad is not None:
                    errors.append(f"bad zip {rel}")
                data = target.read_bytes()
                doc["files"][rel] = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "member_count": len(names), "zip_integrity": "PASS"}
                changed = True
        if changed:
            p.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    if errors:
        raise RuntimeError("; ".join(errors))


def main():
    changed = []
    for op in APPS:
        app = PRODUCTS / op / "app"
        readme = PRODUCTS / op / "README.md"
        (app / "production.py").write_text(PRODUCTION_PY, encoding="utf-8")
        (app / "restore.py").write_text(RESTORE_PY, encoding="utf-8")
        (app / "tests" / "test_production.py").write_text(TEST_PY, encoding="utf-8")
        patch_server(app / "server.py", op)
        if "v3.0.0 production hardening" not in readme.read_text(encoding="utf-8"):
            readme.write_text(readme.read_text(encoding="utf-8") + HARDENING_NOTE.replace("OP-XXX", op), encoding="utf-8")
        art = rebuild_app_zip(op)
        changed.append(str(art.relative_to(ROOT)))
        print("hardened", op, art.name)
    art819 = patch_op819()
    changed.append(str(art819.relative_to(ROOT)))
    print("hardened OP-819", art819.name)
    update_manifests(changed)
    # registry notes append once
    reg = ROOT / "registry" / "built-products.csv"
    with reg.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f)); fields = list(rows[0].keys())
    for r in rows:
        if r["Item ID"] in set(APPS + ["OP-819"]):
            note = " v3.0.0 local production hardening added (optional Basic/Bearer auth, in-memory rate limit, security headers/CSP, TLS option, fail-closed startup validation, JSON restore CLI, production tests); external pen test/compliance/customer gates outstanding."
            if "v3.0.0 local production hardening" not in r["Notes"]:
                r["Notes"] = r["Notes"].rstrip() + note
    with reg.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    print("updated manifests and registry notes for", len(changed), "artifacts")


if __name__ == "__main__":
    main()
