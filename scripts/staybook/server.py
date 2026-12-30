"""Optional single-device snapshot archive for the adjacent Staybook edition."""
import argparse
from contextlib import closing
from datetime import date, datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import sqlite3
import unicodedata

ROOT = Path(__file__).resolve().parent
TOKEN = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,19}")
MAX_BYTES = 2 * 1024 * 1024


def expect(condition):
    if not condition:
        raise ValueError("Invalid project")


def validate_value(value, kind):
    expect(isinstance(value, str) and len(value) <= 160 and value == value.strip())
    expect(not any(unicodedata.category(ch) in {"Cc","Cf","Cs","Zl","Zp"} for ch in value))
    if isinstance(kind, list):
        expect(value in kind)
        return
    if kind.endswith("?") and value == "":
        return
    kind = kind.rstrip("?")
    expect(value)
    if kind == "date":
        expect(re.fullmatch(r"(19|20|21)[0-9]{2}-[0-9]{2}-[0-9]{2}", value))
        date.fromisoformat(value)
    elif kind == "time":
        expect(re.fullmatch(r"([01][0-9]|2[0-3]):[0-5][0-9]", value))
    elif kind == "id":
        expect(TOKEN.fullmatch(value))
    elif kind == "count":
        expect(re.fullmatch("[1-9][0-9]{0,2}", value))
    elif kind in {"amount","rate"}:
        digits = 6 if kind == "rate" else 10
        expect(re.fullmatch(r"(0|[1-9][0-9]{0,"+str(digits-1)+r"})(\.[0-9]{1,2})?", value))
        expect(int(value.replace(".","")) > 0)
    elif kind == "short":
        expect(len(value) <= 48)
    else:
        expect(kind == "text")


def validate(doc, spec):
    expect(type(doc) is dict and set(doc) == {"format","ref","currency","sample","sheets"})
    expect(doc["format"] == "staybook/1" and type(doc["sample"]) is bool)
    validate_value(doc["ref"],"id")
    expect(doc["currency"] in spec["currencies"])
    expect(type(doc["sheets"]) is dict and doc["sheets"].keys() == spec["forms"].keys())
    for code, rows in doc["sheets"].items():
        expect(type(rows) is list and len(rows) <= 150)
        fields = spec["forms"][code]["fields"]
        seen = set()
        for row in rows:
            expect(type(row) is dict and set(row) == {x[0] for x in fields})
            for key, _, kind in fields:
                validate_value(row[key],kind)
            key = row["id"].upper()
            expect(key not in seen)
            seen.add(key)
            if code == "OP-212":
                days = (date.fromisoformat(row["until"])-date.fromisoformat(row["day"])).days
                expect(1 <= days <= 3660)
            elif code == "OP-213":
                expect(not row["end"] or row["end"] >= row["day"])
                expect(bool(row["end"]) == bool(row["after"]) == (row["review"] != "Pending"))
            elif code == "OP-215":
                expect(row["review"] >= row["day"] and bool(row["closed"]) == bool(row["outcome"]))
                expect(not row["closed"] or row["closed"] >= row["day"])
        if code == "OP-214":
            held = {}
            for row in sorted(rows, key=lambda x: (x["day"],x["time"],x["id"].upper())):
                pair = row["item"].upper(),row["holder"].upper()
                when = row["day"],row["time"]
                last, total = held.get(pair,(None,0))
                total += int(row["qty"])*(1 if row["action"] == "Issue" else -1)
                expect(last != when and total >= 0)
                held[pair] = when,total


class Handler(BaseHTTPRequestHandler):
    timeout = 12

    def log_message(self, *args):
        pass

    def send(self, status, value=None):
        html = isinstance(value, bytes)
        body = value if html else json.dumps(value,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", ("text/html" if html else "application/json")+"; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(body)

    def local(self, write=False):
        host = "127.0.0.1:"+str(self.server.server_port)
        origin = self.headers.get_all("Origin")
        return (self.headers.get_all("Host") == [host] and
                (origin == ["http://"+host] or (not write and origin is None)) and
                self.headers.get("Sec-Fetch-Site","none") in ("none","same-origin"))

    def do_GET(self):
        if not self.local():
            return self.send(403)
        if self.path in ("/","/index.html"):
            return self.send(200,self.server.page)
        with closing(sqlite3.connect(self.server.db)) as conn:
            if self.path == "/api/snapshots":
                recent = conn.execute("SELECT id,ref,stamp,sample FROM snapshots WHERE edition=? ORDER BY id DESC",
                                      (self.server.edition,))
                return self.send(200,[dict(id=i,ref=r,date=s,sample=bool(a)) for i,r,s,a in recent])
            match = re.fullmatch(r"/api/snapshots/([1-9][0-9]{0,17})",self.path)
            if match:
                row = conn.execute("SELECT body FROM snapshots WHERE edition=? AND id=?",
                                   (self.server.edition,int(match[1]))).fetchone()
                if row:
                    return self.send(200,json.loads(row[0]))
        self.send(404)

    def do_POST(self):
        if not self.local(write=True):
            return self.send(403)
        if self.path != "/api/snapshots":
            return self.send(404)
        if self.headers.get_content_type() != "application/json":
            return self.send(415)
        sizes = self.headers.get_all("Content-Length") or []
        if ("Transfer-Encoding" in self.headers or len(sizes) != 1 or
                not re.fullmatch("[1-9][0-9]{0,6}",sizes[0]) or int(sizes[0]) > MAX_BYTES):
            return self.send(413)
        try:
            raw = self.rfile.read(int(sizes[0]))
            expect(len(raw)==int(sizes[0]))
            doc = json.loads(raw.decode("utf-8"))
            validate(doc,self.server.spec)
        except (ValueError, RecursionError):
            return self.send(422)
        try:
            with closing(sqlite3.connect(self.server.db)) as conn, conn:
                stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
                job = conn.execute("INSERT INTO snapshots(edition,ref,stamp,sample,body) VALUES(?,?,?,?,?)",
                                   (self.server.edition,doc["ref"],stamp,doc["sample"],json.dumps(doc)))
                saved = job.lastrowid
        except sqlite3.Error:
            return self.send(503)
        self.send(201,{"id":saved})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port",type=int,default=8212)
    parser.add_argument("--db",type=Path,default=ROOT/"Staybook.sqlite3")
    args = parser.parse_args()
    spec = json.loads((ROOT/"forms.json").read_bytes())
    with closing(sqlite3.connect(args.db)) as conn, conn:
        conn.execute("CREATE TABLE IF NOT EXISTS snapshots (id INTEGER PRIMARY KEY, edition TEXT NOT NULL,"
                     "ref TEXT NOT NULL, stamp TEXT NOT NULL, sample INTEGER NOT NULL, body TEXT NOT NULL)")
    with ThreadingHTTPServer(("127.0.0.1",args.port),Handler) as server:
        server.db = args.db
        server.spec = spec
        server.edition = ",".join(sorted(spec["forms"]))
        server.page = (ROOT/"index.html").read_bytes()
        print(f"http://127.0.0.1:{server.server_port}",flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
