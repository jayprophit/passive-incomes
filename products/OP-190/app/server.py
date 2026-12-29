"""Single-user loopback service. No third-party runtime or external network required."""
from contextlib import closing
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import secrets
import sqlite3
import sys

from ledger import MAX_BYTES, decode, totals

PAGE = Path(__file__).with_name("Shiftbook.html")
EMPTY = '{"version":1,"shifts":[]}'


def read(db):
    with closing(sqlite3.connect(db)) as conn:
        return conn.execute("SELECT rev, body FROM ledger WHERE id = 1").fetchone()


def save(db, revision, doc):
    with closing(sqlite3.connect(db)) as conn, conn:
        result = conn.execute("UPDATE ledger SET rev=rev+1, body=? WHERE id=1 AND rev=?",
                              (json.dumps(doc, separators=(",", ":"), ensure_ascii=False), revision))
        return result.rowcount == 1


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass  # No request paths or book data in logs.

    def send(self, status, data, html=False):
        body = (data if html else json.dumps(data, ensure_ascii=False)).encode()
        self.send_response(status)
        self.send_header("Content-Type", ("text/html" if html else "application/json") + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; "
                         "script-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; "
                         "frame-ancestors 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        if self.headers.get_all("Host") != [self.server.host]:
            return False
        origins = self.headers.get_all("Origin", [])
        if origins and origins != ["http://" + self.server.host]:
            return False
        if self.path == "/" and self.command == "GET":
            return True
        return self.headers.get_all("X-Shiftbook-Key") == [self.server.key]

    def do_GET(self):
        if not self.allowed():
            return self.send(403, {"error": "Denied"})
        if self.path == "/":
            return self.send(200, PAGE.read_text(encoding="utf-8").replace(
                'name="book-key" content=""', f'name="book-key" content="{self.server.key}"'), True)
        if self.path != "/api/book":
            return self.send(404, {"error": "No such route"})
        try:
            rev, body = read(self.server.db)
            doc, rows = decode(body.encode())
            self.send(200, {"revision": rev, "book": doc, "totals": totals(rows)})
        except (sqlite3.Error, ValueError, TypeError, RecursionError):
            self.send(500, {"error": "Cannot read the saved book. Keep the database for recovery."})

    def do_PUT(self):
        if not self.allowed() or self.headers.get("Origin") != "http://" + self.server.host:
            return self.send(403, {"error": "Same-origin session required"})
        if self.path != "/api/book":
            return self.send(404, {"error": "No such route"})
        if (self.headers.get_content_type() != "application/json" or "Transfer-Encoding" in self.headers
                or len(self.headers.get_all("Content-Length", [])) != 1):
            return self.send(400, {"error": "Expected JSON with a fixed length"})
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= MAX_BYTES:
                return self.send(413, {"error": "Backup exceeds 2 MB"})
            revision = int(self.headers.get("If-Match", ""))
            if not 0 <= revision < 2**53:
                raise ValueError
            body = self.rfile.read(size)
            if len(body) != size:
                raise ValueError
            doc, rows = decode(body)
            if not save(self.server.db, revision, doc):
                return self.send(409, {"error": "Book changed elsewhere. Reload before editing."})
            self.send(200, {"revision": revision + 1, "totals": totals(rows)})
        except (ValueError, RecursionError):
            self.send(400, {"error": "Check the backup, fields, times and revision."})
        except sqlite3.Error:
            self.send(500, {"error": "Could not write to the local database."})


class LocalServer(ThreadingHTTPServer):
    def get_request(self):
        client, address = super().get_request()
        client.settimeout(8)
        return client, address


def create(db, port=0):
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute("CREATE TABLE IF NOT EXISTS ledger (id INTEGER PRIMARY KEY CHECK(id=1), "
                     "rev INTEGER NOT NULL, body TEXT NOT NULL)")
        conn.execute("INSERT OR IGNORE INTO ledger VALUES(1,0,?)", (EMPTY,))
    http = LocalServer(("127.0.0.1", port), Handler)
    http.db = db
    http.host = "127.0.0.1:" + str(http.server_port)
    http.key = secrets.token_urlsafe(32)
    return http


if __name__ == "__main__":
    folder = Path.home() / ".shiftbook"
    folder.mkdir(mode=0o700, exist_ok=True)
    with create(folder/"shifts.sqlite3", int(sys.argv[1]) if len(sys.argv) > 1 else 0) as http:
        print("Open http://" + http.host + "/ in a browser on this device. Ctrl+C stops the service.", flush=True)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass
