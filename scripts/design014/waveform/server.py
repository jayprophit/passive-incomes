"""Loopback-only PCM16 WAVE inspector; raw audio is not persisted."""
import argparse
import array
import csv
import contextlib
import datetime
import hashlib
import http.server
import io
import json
import math
import pathlib
import re
import sqlite3
import sys
import urllib.parse
import uuid
import wave

MAX_BYTES = 8 * 1024 * 1024
STATIC = pathlib.Path(__file__).resolve().parent
ID = re.compile(r"[0-9a-f]{32}\Z")


def inspect_audio(raw, label):
    try:
        with wave.open(io.BytesIO(raw), "rb") as w:
            channels, width, rate, frames = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
            if channels not in (1, 2) or width != 2 or not 8000 <= rate <= 192000 or not 0 < frames <= MAX_BYTES // (2 * channels):
                raise ValueError("Use a non-empty mono or stereo PCM16 WAV at 8–192 kHz.")
            data = w.readframes(frames)
            if len(data) != frames * channels * 2:
                raise ValueError("Truncated WAVE data.")
    except (wave.Error, EOFError, OSError) as exc:
        raise ValueError("Invalid or unsupported PCM WAVE file.") from exc
    samples = array.array("h")
    samples.frombytes(data)
    if sys.byteorder != "little":
        samples.byteswap()
    result = []
    for n in range(channels):
        channel = samples[n::channels]
        bins = []
        count = min(frames, 160)
        for k in range(count):
            part = channel[k * frames // count:(k + 1) * frames // count]
            bins.append([min(part), max(part)])
        result.append({"peak": max(abs(min(channel)), abs(max(channel))),
                       "rms": round(math.sqrt(sum(x*x for x in channel) / frames), 3),
                       "bins": bins})
    return {"filename": label, "channels": channels, "sample_rate": rate, "frames": frames,
            "duration_seconds": round(frames / rate, 6), "channel_stats": result,
            "sha256": hashlib.sha256(raw).hexdigest()}


@contextlib.contextmanager
def connect(db):
    c = sqlite3.connect(db, timeout=10)
    c.row_factory = sqlite3.Row
    try:
        with c:
            yield c
    finally:
        c.close()


def initialise(db):
    with connect(db) as c:
        c.execute("CREATE TABLE IF NOT EXISTS reports (id TEXT PRIMARY KEY, digest TEXT UNIQUE NOT NULL, created TEXT NOT NULL, report TEXT NOT NULL)")


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"
    def log_message(self, *_):
        pass

    def send(self, status, body, content_type="application/json; charset=utf-8", extra=None):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.send_header("Referrer-Policy", "no-referrer")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def error(self, status, message):
        self.send(status, {"error": message})

    def permitted(self, mutate=False):
        host = self.headers.get("Host", "")
        port = self.server.server_address[1]
        if host not in (f"127.0.0.1:{port}", f"localhost:{port}"):
            self.error(403, "Loopback host required.")
            return False
        if mutate and self.headers.get("Origin") != f"http://{host}":
            self.error(403, "Same-origin request required.")
            return False
        return True

    def route(self):
        return urllib.parse.urlsplit(self.path).path

    def lookup(self, ident):
        with connect(self.server.db) as c:
            row = c.execute("SELECT report FROM reports WHERE id = ?", (ident,)).fetchone()
        return json.loads(row[0]) if row else None

    def do_GET(self):
        if not self.permitted():
            return
        route = self.route()
        files = {"/": ("index.html", "text/html; charset=utf-8"), "/styles.css": ("styles.css", "text/css; charset=utf-8"), "/app.js": ("app.js", "application/javascript; charset=utf-8")}
        if route in files:
            name, content_type = files[route]
            self.send(200, (STATIC / name).read_bytes(), content_type)
            return
        if route == "/api/reports":
            with connect(self.server.db) as c:
                rows = c.execute("SELECT report FROM reports ORDER BY created DESC, id DESC LIMIT 100").fetchall()
            reports = [json.loads(r[0]) for r in rows]
            self.send(200, [{k: r[k] for k in ("id", "filename", "duration_seconds", "channels", "sample_rate", "created")} for r in reports])
            return
        p = route.split("/")
        if len(p) in (4, 5) and p[:3] == ["", "api", "reports"] and ID.fullmatch(p[3]) and (len(p) == 4 or p[4] == "csv"):
            report = self.lookup(p[3])
            if report is None:
                self.error(404, "Report not found.")
            elif len(p) == 4:
                self.send(200, report)
            else:
                f = io.StringIO(newline="")
                wr = csv.writer(f)
                wr.writerow(["channel", "start_frame", "end_frame_exclusive", "min_pcm16", "max_pcm16"])
                for i, channel in enumerate(report["channel_stats"], 1):
                    size = len(channel["bins"])
                    for j, (lo, hi) in enumerate(channel["bins"]):
                        wr.writerow([i, j*report["frames"]//size, (j+1)*report["frames"]//size, lo, hi])
                self.send(200, f.getvalue().encode(), "text/csv; charset=utf-8", {"Content-Disposition": 'attachment; filename="waveform.csv"'})
            return
        self.error(404, "Not found.")

    def do_POST(self):
        if not self.permitted(True):
            return
        if self.route() != "/api/reports":
            return self.error(404, "Not found.")
        if self.headers.get("Transfer-Encoding") or not re.fullmatch(r"[0-9]{1,10}", self.headers.get("Content-Length", "")):
            return self.error(411, "Valid Content-Length required.")
        size = int(self.headers["Content-Length"])
        if size > MAX_BYTES:
            return self.error(413, "File exceeds 8 MiB.")
        if self.headers.get_content_type() not in ("audio/wav", "audio/x-wav", "application/octet-stream"):
            return self.error(415, "Upload a PCM16 WAV.")
        self.connection.settimeout(15)
        try:
            raw = self.rfile.read(size)
            if len(raw) != size:
                return self.error(400, "Incomplete upload.")
            label = urllib.parse.unquote(self.headers.get("X-Filename", "audio.wav"))
            label = "".join(x for x in label if x.isprintable())[:120] or "audio.wav"
            result = inspect_audio(raw, label)
        except (ValueError, TimeoutError) as exc:
            return self.error(400, str(exc))
        result.update(id=uuid.uuid4().hex, created=datetime.datetime.now(datetime.timezone.utc).isoformat())
        with connect(self.server.db) as c:
            cur = c.execute("INSERT OR IGNORE INTO reports VALUES (?, ?, ?, ?)", (result["id"], result["sha256"], result["created"], json.dumps(result)))
            if cur.rowcount == 0:
                result = json.loads(c.execute("SELECT report FROM reports WHERE digest = ?", (result["sha256"],)).fetchone()[0])
                status = 200
            else:
                status = 201
        self.send(status, result)

    def do_DELETE(self):
        if not self.permitted(True):
            return
        p = self.route().split("/")
        if len(p) != 4 or p[:3] != ["", "api", "reports"] or not ID.fullmatch(p[3]):
            return self.error(404, "Not found.")
        with connect(self.server.db) as c:
            changed = c.execute("DELETE FROM reports WHERE id=?", (p[3],)).rowcount
        self.send(200 if changed else 404, {"deleted": bool(changed)})


def make_server(db, port=8080):
    initialise(db)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.db = db
    return server


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", default="waveform.sqlite3")
    p.add_argument("--port", type=int, default=8080)
    args = p.parse_args()
    with make_server(args.db, args.port) as server:
        print(f"http://127.0.0.1:{server.server_address[1]}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
