"""Loopback-only video clip trimmer. Original media remains local."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from contextlib import contextmanager
import argparse,json,sqlite3,subprocess,uuid,math,re,shutil,threading,urllib.parse,os
HERE=Path(__file__).resolve().parent
MAX_UPLOAD=32*1024*1024
MAX_OUTPUT=64*1024*1024
MAX_SECONDS=120
IDENT=re.compile(r"[a-f0-9]{32}")
@contextmanager
def connection(path):
    c=sqlite3.connect(path,timeout=5)
    try:
        with c:yield c
    finally:c.close()
def command(args,timeout):
    r=subprocess.run(args,capture_output=True,text=True,timeout=timeout,check=False)
    if r.returncode:raise ValueError("Media tool could not process the file")
    return r.stdout
def probe(path):
    raw=command(["ffprobe","-v","error","-protocol_whitelist","file,pipe","-show_entries","format=duration,format_name:stream=codec_type,codec_name,width,height,avg_frame_rate","-of","json",str(path)],20)
    d=json.loads(raw);streams=d.get("streams",[])
    if len(streams)>8:raise ValueError("Too many streams")
    vids=[s for s in streams if s.get("codec_type")=="video"]
    if len(vids)!=1:raise ValueError("Exactly one video stream required")
    s=vids[0];duration=float(d["format"]["duration"]);width=int(s["width"]);height=int(s["height"])
    if not math.isfinite(duration) or not 0<duration<=MAX_SECONDS or not 16<=width<=1920 or not 16<=height<=1920 or width*height>1920*1080:raise ValueError("Input duration or resolution outside limits")
    rate=s.get("avg_frame_rate","0/1").split("/")
    if len(rate)!=2 or int(rate[1])<=0 or not 0<float(rate[0])/int(rate[1])<=120:raise ValueError("Unsupported frame rate")
    return {"duration":duration,"width":width,"height":height,"codec":s.get("codec_name","unknown"),"has_audio":any(v.get("codec_type")=="audio" for v in streams)}
def finite(x):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x):raise ValueError("Expected finite number")
    return float(x)
def create(root,port):
    root=Path(root).resolve();root.mkdir(parents=True,exist_ok=True);db=root/"clips.sqlite3";gate=threading.Lock()
    if not all(shutil.which(x) for x in ("ffmpeg","ffprobe")):raise RuntimeError("FFmpeg and ffprobe are required on PATH")
    with connection(db) as c:c.execute("CREATE TABLE IF NOT EXISTS projects (id TEXT PRIMARY KEY, name TEXT NOT NULL, media JSON NOT NULL, export JSON)")
    def lookup(ident):
        with connection(db) as c:row=c.execute("SELECT name,media,export FROM projects WHERE id=?",(ident,)).fetchone()
        return None if row is None else {"id":ident,"name":row[0],**json.loads(row[1]),"export":json.loads(row[2]) if row[2] else None}
    def input_file(ident):return root/ident/"source.media"
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def permitted(self,change=False):
            host=self.headers.get("Host","")
            if host not in {f"127.0.0.1:{self.server.server_port}",f"localhost:{self.server.server_port}"} or (change and self.headers.get("Origin")!="http://"+host):
                self.send(403,{"error":"Loopback host and same-origin mutation required"});return False
            return True
        def head(self,status,n,typ,download=None):
            self.send_response(status);self.send_header("Content-Type",typ);self.send_header("Content-Length",str(n));self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.send_header("Content-Security-Policy","default-src 'self'; style-src 'self'; script-src 'self'; media-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'")
            if download:self.send_header("Content-Disposition",'attachment; filename="'+download+'"')
            self.end_headers()
        def send(self,status,obj):
            b=json.dumps(obj,allow_nan=False).encode();self.head(status,len(b),"application/json; charset=utf-8");self.wfile.write(b)
        def do_GET(self):
            if not self.permitted():return
            path=urllib.parse.urlsplit(self.path).path
            if path=="/api/projects":
                with connection(db) as c:ids=[x[0] for x in c.execute("SELECT id FROM projects ORDER BY rowid DESC").fetchall()]
                self.send(200,[v for x in ids if (v:=lookup(x))]);return
            m=re.fullmatch(r"/api/projects/([a-f0-9]{32})/download",path)
            if m:
                with gate:
                    p=lookup(m[1])
                    if not p or not p["export"]:self.send(404,{"error":"No export"});return
                    ext=p["export"]["format"];f=root/m[1]/("clip."+ext)
                    if not f.is_file():self.send(404,{"error":"Export file missing"});return
                    self.head(200,f.stat().st_size,"video/mp4" if ext=="mp4" else "video/webm","clip."+ext)
                    with f.open("rb") as source:shutil.copyfileobj(source,self.wfile)
                return
            files={"/":("index.html","text/html"),"/app.js":("app.js","application/javascript"),"/styles.css":("styles.css","text/css")}
            if path not in files:self.send(404,{"error":"Not found"});return
            file,typ=files[path];b=(HERE/file).read_bytes();self.head(200,len(b),typ+"; charset=utf-8");self.wfile.write(b)
        def do_POST(self):
            if not self.permitted(True):return
            if self.headers.get("Transfer-Encoding"):self.send(400,{"error":"Chunked request unsupported"});return
            if self.path=="/api/import":
                with gate:self.import_video()
                return
            m=re.fullmatch(r"/api/projects/([a-f0-9]{32})/trim",self.path)
            if m:
                with gate:self.trim(m[1])
                return
            self.send(404,{"error":"Not found"})
        def import_video(self):
            ident=uuid.uuid4().hex;directory=root/ident
            try:
                n=int(self.headers.get("Content-Length","-1"))
                if not 12<=n<=MAX_UPLOAD:raise ValueError("Upload 12 bytes–32 MiB")
                if self.headers.get_content_type()!="application/octet-stream":raise ValueError("Raw video upload required")
                name=urllib.parse.unquote(self.headers.get("X-File-Name","video"));name=Path(name.replace("\\","/")).name[:100];name="".join(ch for ch in name if ch.isprintable()) or "video"
                with connection(db) as c:
                    if c.execute("SELECT count(*) FROM projects").fetchone()[0]>=12:raise ValueError("Delete a project first (12 limit)")
                directory.mkdir();f=input_file(ident)
                self.connection.settimeout(30)
                with f.open("wb") as out:
                    remaining=n
                    while remaining:
                        b=self.rfile.read(min(remaining,65536))
                        if not b:raise ValueError("Truncated upload")
                        out.write(b);remaining-=len(b)
                with f.open("rb") as media:magic=media.read(12)
                if magic[4:8]!=b"ftyp" and magic[:4]!=b"\x1aE\xdf\xa3":raise ValueError("Only MP4/Matroska/WebM container headers are accepted")
                info=probe(f)
                with connection(db) as c:c.execute("INSERT INTO projects(id,name,media) VALUES(?,?,?)",(ident,name,json.dumps(info)))
            except (ValueError,KeyError,TypeError,OverflowError,OSError,subprocess.TimeoutExpired,sqlite3.Error) as e:
                shutil.rmtree(directory,ignore_errors=True);self.send(400,{"error":str(e) if isinstance(e,ValueError) else "Import failed; use a trusted supported video within limits"});return
            self.send(201,lookup(ident))
        def trim(self,ident):
            p=lookup(ident)
            if not p:self.send(404,{"error":"Project not found"});return
            temp=None
            try:
                n=int(self.headers.get("Content-Length","-1"))
                if not 0<n<=2048 or self.headers.get_content_type()!="application/json":raise ValueError("Small JSON request required")
                self.connection.settimeout(15)
                data=json.loads(self.rfile.read(n))
                if set(data)!={"start","end","format"}:raise ValueError("Expected start, end and format")
                start=finite(data["start"]);end=finite(data["end"]);ext=data["format"]
                if ext not in ("mp4","webm") or not 0<=start<end<=p["duration"] or end-start<.25:raise ValueError("Choose a segment within the source, at least 0.25 seconds")
                temp=root/ident/("candidate."+ext)
                codec=["-c:v","libx264","-preset","fast","-crf","22","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart"] if ext=="mp4" else ["-c:v","libvpx-vp9","-b:v","0","-crf","32","-deadline","realtime","-cpu-used","4","-pix_fmt","yuv420p","-c:a","libopus"]
                command(["ffmpeg","-v","error","-nostdin","-y","-protocol_whitelist","file,pipe","-threads","2","-ss",f"{start:.6f}","-i",str(input_file(ident)),"-t",f"{end-start:.6f}","-map","0:v:0","-map","0:a:0?","-map_metadata","-1","-map_chapters","-1","-filter_threads","2",*codec,"-threads","2","-fs",str(MAX_OUTPUT),str(temp)],90)
                info=probe(temp)
                if abs(info["duration"]-(end-start))>0.25 or temp.stat().st_size>=MAX_OUTPUT:raise ValueError("Export duration or size failed verification")
                target=root/ident/("clip."+ext);os.replace(temp,target)
                old=p["export"]
                with connection(db) as c:
                    result={"format":ext,"start":start,"end":end,"bytes":target.stat().st_size,**info}
                    c.execute("UPDATE projects SET export=? WHERE id=?",(json.dumps(result),ident))
                if old and old["format"]!=ext:(root/ident/("clip."+old["format"])).unlink(missing_ok=True)
                self.send(200,lookup(ident))
            except (ValueError,KeyError,TypeError,OverflowError,AttributeError,OSError,subprocess.TimeoutExpired,sqlite3.Error) as e:
                if temp:temp.unlink(missing_ok=True)
                self.send(400,{"error":str(e) if isinstance(e,ValueError) else "Trim failed; check FFmpeg support and media limits"})
        def do_DELETE(self):
            if not self.permitted(True):return
            m=re.fullmatch(r"/api/projects/([a-f0-9]{32})",self.path)
            if not m:self.send(404,{"error":"Not found"});return
            with gate:
                if not lookup(m[1]):self.send(404,{"error":"Project not found"});return
                try:shutil.rmtree(root/m[1])
                except OSError:self.send(500,{"error":"Could not remove local media"});return
                with connection(db) as c:c.execute("DELETE FROM projects WHERE id=?",(m[1],))
            self.send(200,{"deleted":True})
    return ThreadingHTTPServer(("127.0.0.1",port),Handler)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--port",type=int,default=8767);p.add_argument("--data",type=Path,default=HERE/"local-data");a=p.parse_args()
    with create(a.data,a.port) as s:print(f"http://127.0.0.1:{s.server_port}",flush=True);s.serve_forever()
