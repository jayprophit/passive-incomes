"""Optional local project archive. Standalone page works without Python."""
from contextlib import closing
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import argparse
import json
import re
import sqlite3

ROOT = Path(__file__).resolve().parent
PRODUCT = (ROOT / "product.txt").read_text(encoding="ascii").strip()
assert PRODUCT in ("OP-096", "OP-105")


def valid(doc):
    if (type(doc) is not dict or set(doc) != {"product","version","data"} or
            doc["product"] != PRODUCT or type(doc["version"]) is not int or doc["version"] != 1):
        return False
    data = doc["data"]
    if PRODUCT == "OP-096":
        return (type(data) is list and len(data) == 6 and
                all(type(s) is str and len(s) <= 18 and
                    all(c.isprintable() for c in s) for s in data))
    return (type(data) is dict and set(data) == {"span","sample","drops"} and
            type(data["sample"]) is bool and type(data["span"]) is int and
            data["span"] in (120,150,180) and type(data["drops"]) is list and
            len(data["drops"]) == 9 and
            all(n is None or type(n) is int and 0 <= n <= 100 for n in data["drops"]))


class Archive(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, status, data, kind="application/json"):
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def local(self):
        host = f"127.0.0.1:{self.server.server_port}"
        return (self.headers.get_all("Host") == [host] and
                self.headers.get("Sec-Fetch-Site", "none") in ("none", "same-origin") and
                self.headers.get("Origin", "http://" + host) == "http://" + host)

    def do_GET(self):
        if not self.local():
            return self.send(403, {})
        if self.path in ("/", "/index.html"):
            return self.send(200, (ROOT/"index.html").read_bytes(), "text/html")
        with closing(sqlite3.connect(self.server.db)) as conn:
            if self.path == "/api/projects":
                rows = conn.execute("SELECT id, created FROM projects WHERE product=? ORDER BY id DESC",
                                    (PRODUCT,))
                return self.send(200, [{"id":i,"date":dt} for i,dt in rows])
            m = re.fullmatch(r"/api/projects/([1-9][0-9]{0,17})", self.path)
            if m:
                row = conn.execute("SELECT doc FROM projects WHERE id=? AND product=?",
                                   (int(m[1]),PRODUCT)).fetchone()
                if row:
                    return self.send(200, json.loads(row[0]))
        self.send(404, {})

    def do_POST(self):
        if not self.local() or self.headers.get_all("Origin") != [f"http://127.0.0.1:{self.server.server_port}"]:
            return self.send(403, {})
        if self.path != "/api/projects":
            return self.send(404, {})
        if self.headers.get_content_type() != "application/json":
            return self.send(415, {})
        sizes = self.headers.get_all("Content-Length") or []
        if (len(sizes) != 1 or "Transfer-Encoding" in self.headers or
                not re.fullmatch(r"[1-9][0-9]{0,3}", sizes[0]) or int(sizes[0]) > 8192):
            return self.send(413, {})
        try:
            doc = json.loads(self.rfile.read(int(sizes[0])).decode("utf-8"))
        except (ValueError, RecursionError):
            return self.send(400, {})
        if not valid(doc):
            return self.send(422, {})
        with closing(sqlite3.connect(self.server.db)) as conn, conn:
            cursor = conn.execute("INSERT INTO projects(product,created,doc) VALUES(?,?,?)",
                                  (PRODUCT, datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
                                   json.dumps(doc)))
            saved = cursor.lastrowid
        self.send(201, {"id":saved})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8096 if PRODUCT=="OP-096" else 8105)
    parser.add_argument("--db", type=Path, default=ROOT/(PRODUCT+".sqlite3"))
    args = parser.parse_args()
    with closing(sqlite3.connect(args.db)) as conn, conn:
        conn.execute("CREATE TABLE IF NOT EXISTS projects (id INTEGER PRIMARY KEY, product TEXT, created TEXT, doc TEXT)")
    with ThreadingHTTPServer(("127.0.0.1",args.port), Archive) as httpd:
        httpd.db = args.db
        print(f"http://127.0.0.1:{httpd.server_port}", flush=True)
        httpd.serve_forever()
