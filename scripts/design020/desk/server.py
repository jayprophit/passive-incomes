"""Single-user loopback archive. Versions are saved separately, preserving earlier edits."""
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import argparse
import json
import re
import sqlite3
import uuid
from model import plan

HERE = Path(__file__).resolve().parent
STATIC = {"/":("index.html","text/html"),"/style.css":("style.css","text/css"),
          "/app.js":("app.js","application/javascript"),"/sample.js":("sample.js","application/javascript")}
LIMIT = 512*1024


def create(path, port=0):
    def db():
        return closing(sqlite3.connect(path,timeout=4))

    with db() as con, con:
        con.execute("CREATE TABLE IF NOT EXISTS versions(id TEXT PRIMARY KEY, title TEXT, body TEXT)")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def reply(self, code, data, mime="application/json"):
            body=data if isinstance(data,bytes) else json.dumps(data,allow_nan=False).encode()
            self.send_response(code)
            self.send_header("Content-Type",mime+"; charset=utf-8")
            self.send_header("Content-Length",str(len(body)))
            self.send_header("Content-Security-Policy","default-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.end_headers()
            self.wfile.write(body)

        def allowed(self, write=False):
            host=self.headers.get("Host")
            if host not in {f"{h}:{self.server.server_port}" for h in ("localhost","127.0.0.1")} or (
                    write and self.headers.get("Origin") != "http://"+host):
                self.reply(403,{"error":"Use the local application in its own browser tab"})
                return False
            return True

        def do_GET(self):
            if not self.allowed():
                return
            if self.path in STATIC:
                filename,mime=STATIC[self.path]
                return self.reply(200,(HERE/filename).read_bytes(),mime)
            with db() as con:
                if self.path=="/api/versions":
                    rows=con.execute("SELECT id,title FROM versions ORDER BY rowid DESC LIMIT 100")
                    return self.reply(200,[dict(id=k,title=v) for k,v in rows])
                key=re.fullmatch(r"/api/versions/([a-f0-9]{32})",self.path)
                if key:
                    row=con.execute("SELECT body FROM versions WHERE id=?", (key[1],)).fetchone()
                    if row:
                        return self.reply(200,plan(json.loads(row[0])))
            self.reply(404,{"error":"Version or file missing"})

        def do_POST(self):
            if not self.allowed(True):
                return
            if self.path!="/api/versions":
                return self.reply(404,{"error":"Unknown route"})
            try:
                if self.headers.get_content_type()!="application/json" or self.headers.get("Transfer-Encoding"):
                    raise ValueError("Send JSON")
                n=int(self.headers.get("Content-Length","0"))
                if not 1 <= n <= LIMIT:
                    return self.reply(413,{"error":"Keep project files under 512 KiB"})
                self.connection.settimeout(10)
                raw=self.rfile.read(n)
                if len(raw)!=n:
                    raise ValueError("Incomplete request")
                result=plan(json.loads(raw.decode("utf-8")))
                key=uuid.uuid4().hex
                with db() as con, con:
                    con.execute("BEGIN IMMEDIATE")
                    if con.execute("SELECT COUNT(*) FROM versions").fetchone()[0]>=100:
                        return self.reply(409,{"error":"Archive full. Delete a version first."})
                    con.execute("INSERT INTO versions VALUES(?,?,?)",
                                (key,result["project"]["title"],json.dumps(result["project"])))
                self.reply(201,dict(id=key,**result))
            except (ValueError,TypeError,RecursionError,TimeoutError):
                self.reply(400,{"error":"Invalid project. Check the text, shot count and frames."})
            except sqlite3.Error:
                self.reply(503,{"error":"Archive unavailable. Export JSON to keep a copy."})

        def do_DELETE(self):
            if not self.allowed(True):
                return
            key=re.fullmatch(r"/api/versions/([a-f0-9]{32})",self.path)
            if key:
                with db() as con, con:
                    count=con.execute("DELETE FROM versions WHERE id=?",(key[1],)).rowcount
                if count:
                    return self.reply(200,{"deleted":True})
            self.reply(404,{"error":"Version missing"})

    return ThreadingHTTPServer(("127.0.0.1",port),Handler)


if __name__=="__main__":
    args=argparse.ArgumentParser()
    args.add_argument("--port",type=int,default=8769)
    args.add_argument("--db",type=Path,default=HERE/"versions.sqlite3")
    config=args.parse_args()
    with create(config.db,config.port) as server:
        print(f"http://127.0.0.1:{server.server_port}",flush=True)
        server.serve_forever()
