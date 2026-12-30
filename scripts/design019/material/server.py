"""Local-only estimate archive API and static interface."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from contextlib import contextmanager
import sqlite3,json,uuid,argparse,urllib.parse,os,re
from model import calculate
HERE=Path(__file__).resolve().parent
@contextmanager
def connect(path):
    db=sqlite3.connect(path,timeout=5)
    try:
        with db:yield db
    finally:db.close()
def create(db,port):
    with connect(db) as c:c.execute("CREATE TABLE IF NOT EXISTS estimates (id TEXT PRIMARY KEY, payload TEXT NOT NULL, created INTEGER NOT NULL)")
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def permitted(self,change=False):
            host=self.headers.get("Host","")
            if host not in {f"127.0.0.1:{self.server.server_port}",f"localhost:{self.server.server_port}"} or (change and self.headers.get("Origin")!="http://"+host):
                self.send(403,{"error":"Loopback host and same-origin mutation required"});return False
            return True
        def response(self,code,body,typ):
            self.send_response(code);self.send_header("Content-Type",typ);self.send_header("Content-Length",str(len(body)));self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Content-Security-Policy","default-src 'self'; script-src 'self'; style-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(body)
        def send(self,status,data):self.response(status,json.dumps(data,allow_nan=False).encode(),"application/json; charset=utf-8")
        def do_GET(self):
            if not self.permitted():return
            path=urllib.parse.urlsplit(self.path).path
            if path=="/api/estimates":
                with connect(db) as c:rows=c.execute("SELECT id,payload FROM estimates ORDER BY created DESC,id LIMIT 100").fetchall()
                self.send(200,[{"id":i,"input":json.loads(p)} for i,p in rows]);return
            static={"/":("index.html","text/html"),"/app.js":("app.js","application/javascript"),"/styles.css":("styles.css","text/css")}
            if path not in static:self.send(404,{"error":"Not found"});return
            file,typ=static[path];self.response(200,(HERE/file).read_bytes(),typ+"; charset=utf-8")
        def do_POST(self):
            if not self.permitted(True):return
            if self.path!="/api/estimates":self.send(404,{"error":"Not found"});return
            try:
                if self.headers.get_content_type()!="application/json" or self.headers.get("Transfer-Encoding"):raise ValueError("JSON body required")
                n=int(self.headers.get("Content-Length","-1"))
                if not 0<n<=32768:raise ValueError("Body limited to 32 KiB")
                self.connection.settimeout(10)
                raw=json.loads(self.rfile.read(n));result=calculate(raw);ident=uuid.uuid4().hex
                with connect(db) as c:
                    c.execute("BEGIN IMMEDIATE")
                    if c.execute("SELECT COUNT(*) FROM estimates").fetchone()[0]>=100:raise ValueError("Delete an old estimate first (100 limit)")
                    c.execute("INSERT INTO estimates VALUES(?,?,strftime('%s','now'))",(ident,json.dumps(raw,allow_nan=False)))
                self.send(201,{"id":ident,"result":result})
            except (ValueError,TypeError,OverflowError,KeyError,OSError):self.send(400,{"error":"Invalid estimate or storage limit; check the documented input ranges"})
        def do_DELETE(self):
            if not self.permitted(True):return
            m=re.fullmatch(r"/api/estimates/([a-f0-9]{32})",self.path)
            if not m:self.send(404,{"error":"Not found"});return
            with connect(db) as c:n=c.execute("DELETE FROM estimates WHERE id=?",(m[1],)).rowcount
            self.send(200 if n else 404,{"deleted":bool(n)})
    return ThreadingHTTPServer(("127.0.0.1",port),Handler)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--port",type=int,default=8768);p.add_argument("--db",type=Path,default=HERE/"estimates.sqlite3");a=p.parse_args()
    with create(a.db,a.port) as s:print(f"http://127.0.0.1:{s.server_port}",flush=True);s.serve_forever()
