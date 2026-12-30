#!/usr/bin/env python3
"""Dependency-free full-stack prototype API and static server.

Frontend: responsive PWA in ./static
Backend:  Python 3 standard-library HTTP JSON API
Database: SQLite via ./db.py
Run: python3 server.py --port 8080 --host 127.0.0.1
Never expose directly to the public internet without TLS, authentication and review.
"""
from __future__ import annotations
import argparse, csv, hashlib, io, json, mimetypes, os, ssl, sys, zipfile
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"
sys.path.insert(0, str(APP_DIR))
from db import AppDB, TABLES, APP_ID, APP_TITLE, APP_DESCRIPTION, BOUNDARIES, META, READ_ONLY, SCHEMA_VERSION  # noqa: E402
import production as prod  # noqa: E402

DEFAULT_DB = "impact.db" if APP_ID == "OP-881" else "rewards.db"
DB_PATH = os.environ.get("APP_DB", str(APP_DIR / "data" / DEFAULT_DB))

class Handler(BaseHTTPRequestHandler):
    server_version = APP_ID + "Prototype/1.0"
    def log_message(self, fmt, *args): return
    def _send(self, status, body: bytes, content_type="application/json", extra_headers=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        for k, v in prod.SECURITY_HEADERS.items(): self.send_header(k, v)
        for k, v in (extra_headers or {}).items(): self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)
    def _json(self, status, data): self._send(status, json.dumps(data).encode("utf-8"))
    def _guard(self):
        if not prod.rate_limit_ok(self.client_address[0]):
            self._json(429, {"error": "rate limit exceeded"}); return False
        ok, challenge = prod.check_auth(self.headers)
        if not ok:
            self._send(401, json.dumps({"error": "authentication required"}).encode("utf-8"), extra_headers=challenge); return False
        return True
    def do_OPTIONS(self):
        if self._guard(): self._send(204, b"", "text/plain")
    def _error(self, status, message): self._json(status, {"error": message})
    def _read_json(self):
        try: length = int(self.headers.get("Content-Length", "0"))
        except ValueError: length = 0
        if length <= 0: return {}
        if length > 2_000_000: raise ValueError("request body too large")
        data = json.loads(self.rfile.read(length).decode("utf-8"))
        if not isinstance(data, dict): raise ValueError("JSON object required")
        return data
    def _serve_static(self, path):
        if path == "/sw.js": file_path = STATIC_DIR / "sw.js"
        elif path == "/manifest.webmanifest": file_path = STATIC_DIR / "manifest.webmanifest"
        else:
            rel = path.lstrip("/") or "index.html"
            if rel.startswith("static/"): rel = rel[len("static/"):]
            candidate = (STATIC_DIR / rel).resolve()
            if STATIC_DIR.resolve() not in candidate.parents and candidate != STATIC_DIR.resolve():
                self._error(HTTPStatus.FORBIDDEN, "forbidden path"); return
            file_path = candidate
            if file_path.is_dir(): file_path = file_path / "index.html"
        if not file_path.exists() or not file_path.is_file():
            self._error(HTTPStatus.NOT_FOUND, "not found"); return
        ctype = mimetypes.guess_type(str(file_path))[0] or "application/octet-stream"
        if file_path.suffix == ".js": ctype = "application/javascript; charset=utf-8"
        if file_path.suffix == ".css": ctype = "text/css; charset=utf-8"
        if file_path.suffix == ".webmanifest": ctype = "application/manifest+json; charset=utf-8"
        if file_path.suffix == ".html": ctype = "text/html; charset=utf-8"
        self._send(HTTPStatus.OK, file_path.read_bytes(), ctype)
    def do_GET(self):
        if not self._guard(): return
        parsed = urlparse(self.path); path = unquote(parsed.path)
        if path == "/api/health": self._json(200, {"ok": True, "app": APP_ID, "title": APP_TITLE, "version": "1.0.0", "schema_version": SCHEMA_VERSION}); return
        if path == "/api/meta":
            self._json(200, {"app_id": APP_ID, "title": APP_TITLE, "description": APP_DESCRIPTION, "tables": META, "boundaries": BOUNDARIES}); return
        if path == "/api/summary":
            try: self._json(200, AppDB(DB_PATH).summary())
            except Exception as exc: self._error(500, str(exc))
            return
        if path == "/api/export":
            try:
                body = json.dumps(AppDB(DB_PATH).export_all(), indent=2).encode("utf-8")
                self._send(200, body, "application/json", {"Content-Disposition": f'attachment; filename="{APP_ID}-export.json"'})
            except Exception as exc: self._error(500, str(exc))
            return
        if path == "/api/evidence.zip":
            try:
                dbobj = AppDB(DB_PATH)
                dbobj.log_event("EXPORT", "evidence zip")
                exported = dbobj.export_all()
                summary = dbobj.summary()
                entries = {}
                entries["data.json"] = json.dumps(exported, indent=2).encode("utf-8")
                entries["summary.json"] = json.dumps(summary, indent=2).encode("utf-8")
                audit_rows = exported.get("audit_events", [])
                buf = io.StringIO(); cw = csv.DictWriter(buf, fieldnames=["action", "table_name", "record_id", "actor", "details", "created_at"])
                cw.writeheader()
                for row in audit_rows:
                    cw.writerow({k: row.get(k, "") for k in cw.fieldnames})
                entries["audit.csv"] = buf.getvalue().encode("utf-8")
                entries["README.txt"] = (f"{APP_ID} evidence export\nGenerated UTC: {datetime.now(timezone.utc).isoformat(timespec='seconds')}\n"
                    "Prototype records/arithmetic only. Not financial, legal, tax, compliance or security certification. "
                    "No custody, payments, tokens, payouts, live data or external execution. Verify provenance and backup before use.\n").encode("utf-8")
                manifest = {"app_id": APP_ID, "title": APP_TITLE, "schema_version": SCHEMA_VERSION,
                    "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "boundaries": BOUNDARIES, "limitations": "Narrow prototype export; not tamper-evident, independent audit or compliance evidence.",
                    "files": {}}
                for name, raw in entries.items():
                    manifest["files"][name] = {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}
                entries["manifest.json"] = json.dumps(manifest, indent=2).encode("utf-8")
                zbuf = io.BytesIO()
                with zipfile.ZipFile(zbuf, "w", zipfile.ZIP_DEFLATED) as z:
                    for name in sorted(entries): z.writestr(name, entries[name])
                self._send(200, zbuf.getvalue(), "application/zip", {"Content-Disposition": f'attachment; filename="{APP_ID}-evidence.zip"'})
            except Exception as exc: self._error(500, str(exc))
            return
        if path == "/api/audit":
            try: self._json(200, AppDB(DB_PATH).list_records("audit_events"))
            except Exception as exc: self._error(500, str(exc))
            return
        if path.startswith("/api/"):
            parts = path.split("/")
            if len(parts) >= 3 and parts[2] in TABLES:
                table = parts[2]
                if len(parts) == 3:
                    try: self._json(200, AppDB(DB_PATH).list_records(table))
                    except Exception as exc: self._error(400, str(exc))
                    return
                try: rid = int(parts[3])
                except (IndexError, ValueError): self._error(400, "numeric id required"); return
                row = AppDB(DB_PATH).get_record(table, rid)
                if row is None: self._error(404, "not found")
                else: self._json(200, row)
                return
            self._error(404, "unknown API endpoint"); return
        if path.startswith("/api"): self._error(404, "unknown API endpoint"); return
        self._serve_static(path)
    def _parse_import(self):
        data = self._read_json()
        table = data.get("table", "")
        if table not in TABLES: raise ValueError("unknown or missing table")
        if table in READ_ONLY: raise PermissionError("read-only table")
        fmt = str(data.get("format", "json")).lower()
        if fmt == "json":
            rows = data.get("rows")
            if not isinstance(rows, list): raise ValueError("rows must be a list")
        elif fmt == "csv":
            text = data.get("data", "")
            if not isinstance(text, str): raise ValueError("data must be CSV text")
            rows = list(csv.DictReader(io.StringIO(text)))
        else:
            raise ValueError("format must be json or csv")
        return table, rows
    def do_POST(self):
        if not self._guard(): return
        path = urlparse(self.path).path
        if path in ("/api/import/preview", "/api/import/commit"):
            try:
                table, rows = self._parse_import()
                if path.endswith("/preview"):
                    self._json(200, AppDB(DB_PATH).validate_import(table, rows))
                else:
                    report = AppDB(DB_PATH).import_records(table, rows)
                    if report.get("invalid") or not report.get("imported"):
                        self._json(400, report)
                    else:
                        self._json(201, report)
            except PermissionError as exc:
                self._error(403, str(exc))
            except ValueError as exc:
                self._error(400, str(exc))
            except Exception as exc:
                self._error(500, str(exc))
            return
        parts = path.split("/")
        if len(parts) != 3 or parts[1] != "api" or parts[2] not in TABLES:
            self._error(404, "unknown API endpoint"); return
        if parts[2] in READ_ONLY:
            self._error(403, "read-only table"); return
        try: self._json(201, AppDB(DB_PATH).create_record(parts[2], self._read_json()))
        except ValueError as exc: self._error(400, str(exc))
        except Exception as exc: self._error(500, str(exc))
    def do_PUT(self):
        if not self._guard(): return
        parts = urlparse(self.path).path.split("/")
        if len(parts) != 4 or parts[1] != "api" or parts[2] not in TABLES:
            self._error(404, "unknown API endpoint"); return
        if parts[2] in READ_ONLY:
            self._error(403, "read-only table"); return
        try:
            rid = int(parts[3]); row = AppDB(DB_PATH).update_record(parts[2], rid, self._read_json())
            if row is None: self._error(404, "not found")
            else: self._json(200, row)
        except ValueError as exc: self._error(400, str(exc))
        except Exception as exc: self._error(500, str(exc))
    def do_DELETE(self):
        if not self._guard(): return
        parts = urlparse(self.path).path.split("/")
        if len(parts) != 4 or parts[1] != "api" or parts[2] not in TABLES:
            self._error(404, "unknown API endpoint"); return
        if parts[2] in READ_ONLY:
            self._error(403, "read-only table"); return
        try:
            rid = int(parts[3])
            if AppDB(DB_PATH).delete_record(parts[2], rid): self._json(200, {"deleted": rid})
            else: self._error(404, "not found")
        except ValueError as exc: self._error(400, str(exc))

def main(argv=None):
    parser = argparse.ArgumentParser(description=f"{APP_ID} local-first full-stack prototype (production-hardened baseline)")
    parser.add_argument("--host", default=os.environ.get("APP_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("APP_PORT", "8080")))
    parser.add_argument("--certfile", default=None); parser.add_argument("--keyfile", default=None)
    args = parser.parse_args(argv)
    tls = bool(args.certfile and args.keyfile)
    if bool(args.certfile) != bool(args.keyfile): parser.error("both --certfile and --keyfile are required for TLS")
    problems = prod.validate_startup(args.host, tls)
    if problems:
        for p in problems: print("STARTUP BLOCKED:", p, file=sys.stderr)
        print("Set required environment variables or use loopback-only development defaults.", file=sys.stderr)
        return 2
    httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    if tls:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        ctx.load_cert_chain(args.certfile, args.keyfile); httpd.socket = ctx.wrap_socket(httpd.socket, server_side=True)
    scheme = "https" if tls else "http"
    print(f"{APP_ID} production-hardened prototype running at {scheme}://{args.host}:{args.port}")
    print("Auth required:", prod.REQUIRE_AUTH, "| rate limit/min:", prod.RATE_LIMIT_PER_MIN, "| data:", DB_PATH)
    try: httpd.serve_forever()
    except KeyboardInterrupt: print("Stopped.")
    finally: httpd.server_close()
    return 0

if __name__ == "__main__": main()
