#!/usr/bin/env python3
"""OP-043 Online invoice management — dependency-free full-stack prototype.

Frontend: responsive HTML/CSS/JS PWA in ./static
Backend:  Python 3 standard-library HTTP JSON API in this file
Database: SQLite via ./db.py (portable single-file database)

Run:  python3 server.py --port 8080 --host 127.0.0.1
Never expose directly to the public internet without TLS, authentication and review.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import ssl
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"
sys.path.insert(0, str(APP_DIR))
from db import InvoiceDB, TABLES  # noqa: E402
import production as prod  # v3 production hardening

DB_PATH = os.environ.get("APP_DB", str(APP_DIR / "data" / "invoices.db"))


class Handler(BaseHTTPRequestHandler):
    server_version = "InvoiceAppPrototype/0.1"

    def log_message(self, fmt, *args):
        # Keep console output concise; comment out to debug requests.
        return

    # ---------- helpers ----------
    def _send(self, status, body: bytes, content_type="application/json", extra_headers=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        for k, v in prod.SECURITY_HEADERS.items():
            self.send_header(k, v)
        for k, v in (extra_headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status, data):
        self._send(status, json.dumps(data).encode("utf-8"))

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

    def _error(self, status, message):
        self._json(status, {"error": message})

    def _read_json(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if length <= 0:
            return {}
        if length > 2_000_000:
            raise ValueError("request body too large")
        raw = self.rfile.read(length)
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("JSON object required")
        return data

    def _serve_static(self, path):
        # special root-scoped files for PWA
        if path == "/sw.js":
            file_path = STATIC_DIR / "sw.js"
        elif path == "/manifest.webmanifest":
            file_path = STATIC_DIR / "manifest.webmanifest"
        else:
            rel = path.lstrip("/") or "index.html"
            if rel.startswith("static/"):
                rel = rel[len("static/"):]
            candidate = (STATIC_DIR / rel).resolve()
            if STATIC_DIR.resolve() not in candidate.parents and candidate != STATIC_DIR.resolve():
                self._error(HTTPStatus.FORBIDDEN, "forbidden path"); return
            file_path = candidate
            if file_path.is_dir():
                file_path = file_path / "index.html"
        if not file_path.exists() or not file_path.is_file():
            self._error(HTTPStatus.NOT_FOUND, "not found"); return
        ctype = mimetypes.guess_type(str(file_path))[0] or "application/octet-stream"
        if file_path.suffix == ".js": ctype = "application/javascript; charset=utf-8"
        if file_path.suffix == ".css": ctype = "text/css; charset=utf-8"
        if file_path.suffix == ".webmanifest": ctype = "application/manifest+json; charset=utf-8"
        if file_path.suffix == ".html": ctype = "text/html; charset=utf-8"
        self._send(HTTPStatus.OK, file_path.read_bytes(), ctype)

    # ---------- HTTP verbs ----------
    def do_GET(self):
        if not self._guard():
            return
        parsed = urlparse(self.path)
        path = unquote(parsed.path)
        if path == "/api/health":
            self._json(200, {"ok": True, "app": "OP-043", "version": "0.1.0"}); return
        if path == "/api/invoices/enriched":
            try:
                self._json(200, InvoiceDB(DB_PATH).invoices_enriched())
            except Exception as exc:
                self._error(500, str(exc))
            return
        if path == "/api/summary":
            try:
                self._json(200, InvoiceDB(DB_PATH).summary())
            except Exception as exc:
                self._error(500, str(exc))
            return
        if path == "/api/export":
            try:
                data = InvoiceDB(DB_PATH).export_all()
                body = json.dumps(data, indent=2).encode("utf-8")
                self._send(200, body, "application/json", {"Content-Disposition": 'attachment; filename="invoices-export.json"'})
            except Exception as exc:
                self._error(500, str(exc))
            return
        if path.startswith("/api/"):
            parts = path.split("/")
            # /api/<table> or /api/<table>/<id>
            if len(parts) >= 3 and parts[2] in TABLES:
                table = parts[2]
                if len(parts) == 3:
                    try:
                        self._json(200, InvoiceDB(DB_PATH).list_records(table))
                    except Exception as exc:
                        self._error(400, str(exc))
                    return
                try:
                    rid = int(parts[3])
                except (IndexError, ValueError):
                    self._error(400, "numeric id required"); return
                row = InvoiceDB(DB_PATH).get_record(table, rid)
                if row is None: self._error(404, "not found")
                else: self._json(200, row)
                return
            self._error(404, "unknown API endpoint"); return
        if path.startswith("/api"):
            self._error(404, "unknown API endpoint"); return
        self._serve_static(path)

    def do_POST(self):
        if not self._guard():
            return
        path = urlparse(self.path).path
        if not path.startswith("/api/") or path in ("/api/summary", "/api/export"):
            self._error(404, "unknown API endpoint"); return
        table = path.split("/")[2] if len(path.split("/")) >= 3 else ""
        if table not in TABLES:
            self._error(404, "unknown table"); return
        try:
            data = self._read_json()
            row = InvoiceDB(DB_PATH).create_record(table, data)
            self._json(201, row)
        except ValueError as exc:
            self._error(400, str(exc))
        except Exception as exc:
            self._error(500, str(exc))

    def do_PUT(self):
        if not self._guard():
            return
        path = urlparse(self.path).path
        parts = path.split("/")
        if len(parts) != 4 or parts[1] != "api" or parts[2] not in TABLES:
            self._error(404, "unknown API endpoint"); return
        table = parts[2]
        try:
            rid = int(parts[3])
            data = self._read_json()
            row = InvoiceDB(DB_PATH).update_record(table, rid, data)
            if row is None: self._error(404, "not found")
            else: self._json(200, row)
        except ValueError as exc:
            self._error(400, str(exc))
        except Exception as exc:
            self._error(500, str(exc))

    def do_DELETE(self):
        if not self._guard():
            return
        path = urlparse(self.path).path
        parts = path.split("/")
        if len(parts) != 4 or parts[1] != "api" or parts[2] not in TABLES:
            self._error(404, "unknown API endpoint"); return
        table = parts[2]
        try:
            rid = int(parts[3])
            if InvoiceDB(DB_PATH).delete_record(table, rid):
                self._json(200, {"deleted": rid})
            else:
                self._error(404, "not found")
        except ValueError as exc:
            self._error(400, str(exc))


def main(argv=None):
    parser = argparse.ArgumentParser(description="OP-043 local-first app (v3 production-hardened prototype)")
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
    print(f"OP-043 production-hardened prototype running at {scheme}://{args.host}:{args.port}")
    print("Auth required:", prod.REQUIRE_AUTH, "| rate limit/min:", prod.RATE_LIMIT_PER_MIN, "| data:", DB_PATH)
    print("Press Ctrl+C to stop.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        httpd.server_close()
    return 0

if __name__ == "__main__":
    main()
