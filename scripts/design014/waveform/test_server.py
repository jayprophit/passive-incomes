import contextlib
import http.client
import io
import json
import pathlib
import sqlite3
import struct
import tempfile
import threading
import unittest
import wave
from server import make_server, MAX_BYTES


def audio(channels=2, width=2):
    f = io.BytesIO()
    with wave.open(f, "wb") as w:
        w.setparams((channels,width,8000,0,"NONE","not compressed"))
        w.writeframes(struct.pack("<hhhh", -32768, 0, 16384, -16384) * 200)
    return f.getvalue()


@contextlib.contextmanager
def running(db):
    with make_server(db, 0) as s:
        th = threading.Thread(target=s.serve_forever, daemon=True)
        th.start()
        try:
            yield s.server_address[1]
        finally:
            s.shutdown()
            th.join()


class API(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = str(pathlib.Path(self.tmp.name) / "reports.sqlite3")
        self.run = running(self.db)
        self.port = self.run.__enter__()
        self.addCleanup(self.run.__exit__, None, None, None)

    def request(self, method, path, body=None, headers=None):
        headers = {"Origin": f"http://127.0.0.1:{self.port}", **(headers or {})}
        with contextlib.closing(http.client.HTTPConnection("127.0.0.1", self.port, timeout=4)) as c:
            c.request(method,path,body,headers)
            r = c.getresponse()
            return r.status, dict(r.getheaders()), r.read()

    def post(self, body=None, **headers):
        return self.request("POST","/api/reports",audio() if body is None else body,{"Content-Type":"audio/wav", "X-Filename":"test%20pulse.wav", **headers})

    def test_measurements(self):
        status, _, body = self.post()
        self.assertEqual(201,status)
        r = json.loads(body)
        self.assertEqual((400,8000,2,.05), (r["frames"],r["sample_rate"],r["channels"],r["duration_seconds"]))
        self.assertEqual("test pulse.wav",r["filename"])
        self.assertEqual(32768,r["channel_stats"][0]["peak"])
        self.assertAlmostEqual(25905.379,r["channel_stats"][0]["rms"], places=3)
        self.assertEqual(16384,r["channel_stats"][1]["peak"])
        self.assertEqual(160,len(r["channel_stats"][0]["bins"]))
        self.assertEqual([-32768,16384],r["channel_stats"][0]["bins"][0])

    def test_mono(self):
        r = json.loads(self.post(audio(1))[2])
        self.assertEqual((1,800), (r["channels"],r["frames"]))

    def test_list_detail_and_duplicate(self):
        status,_,body=self.post()
        record=json.loads(body)
        self.assertEqual(status,201)
        a,_,b=self.post()
        self.assertEqual(a,200)
        self.assertEqual(json.loads(b)["id"],record["id"])
        self.assertEqual(len(json.loads(self.request("GET","/api/reports")[2])),1)
        self.assertEqual(json.loads(self.request("GET","/api/reports/"+record["id"])[2]),record)
        with contextlib.closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM reports").fetchone()[0],1)
            self.assertNotIn("raw",[r[1] for r in db.execute("PRAGMA table_info(reports)")])

    def test_csv_and_delete(self):
        ident=json.loads(self.post()[2])["id"]
        st,headers,b=self.request("GET",f"/api/reports/{ident}/csv")
        self.assertEqual(st,200)
        self.assertIn("attachment",headers["Content-Disposition"])
        self.assertEqual(len(b.splitlines()),321)
        self.assertIn(b"1,0,2,-32768,16384",b)
        self.assertEqual(self.request("DELETE",f"/api/reports/{ident}")[0],200)
        self.assertEqual(self.request("GET",f"/api/reports/{ident}")[0],404)

    def test_restart(self):
        ident=json.loads(self.post()[2])["id"]
        with running(self.db) as port:
            with contextlib.closing(http.client.HTTPConnection("127.0.0.1",port)) as c:
                c.request("GET",f"/api/reports/{ident}")
                r=c.getresponse()
                self.assertEqual(r.status,200)
                self.assertEqual(json.loads(r.read())["id"],ident)
        # A closed independent connection must release the DB file even on Windows.
        from server import connect
        with connect(self.db) as c:
            self.assertEqual(c.execute("SELECT COUNT(*) FROM reports").fetchone()[0],1)
        with self.assertRaises(sqlite3.ProgrammingError):
            c.execute("SELECT 1")

    def test_bad_audio(self):
        for data in (b"not wave", audio()[:-2], audio(width=1), audio(channels=3)):
            self.assertEqual(self.post(data)[0],400)

    def test_origin_host_and_type(self):
        self.assertEqual(self.post(Origin="https://example.invalid")[0],403)
        self.assertEqual(self.post(Host="example.invalid")[0],403)
        self.assertEqual(self.post(**{"Content-Type":"text/plain"})[0],415)
        self.assertEqual(self.post(b"",**{"Content-Length":str(MAX_BYTES+1)})[0],413)
        self.assertEqual(self.request("DELETE","/api/reports/"+"a"*32,headers={"Origin":"null"})[0],403)

    def test_static(self):
        st,h,b=self.request("GET","/")
        self.assertEqual(st,200)
        self.assertIn("frame-ancestors 'none'",h["Content-Security-Policy"])
        self.assertIn(b"Waveform Workbench",b)
        self.assertEqual(self.request("GET","/server.py")[0],404)
        self.assertEqual(self.request("GET","/app.js")[0],200)


if __name__ == "__main__":
    unittest.main(verbosity=2)
