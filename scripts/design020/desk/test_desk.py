"""Run in this folder with python test_desk.py -v. One test also requires Node."""
import csv
import io
import json
import sqlite3
import subprocess
import tempfile
import threading
import unittest
from contextlib import contextmanager
from http.client import HTTPConnection
from pathlib import Path

from model import plan, timecode
from server import create

HERE=Path(__file__).resolve().parent


def sample():
    raw=(HERE/"sample.js").read_text(encoding="utf8").strip()
    return json.loads(raw.removeprefix("const SAMPLE = ").removesuffix(";"))


@contextmanager
def serving(path):
    with create(path) as server:
        thread=threading.Thread(target=server.serve_forever,args=(.05,),daemon=True)
        thread.start()
        def call(method="GET",route="/api/versions",data=None,origin=True,declared=None):
            client=HTTPConnection("127.0.0.1",server.server_port,timeout=5)
            headers={"Content-Type":"application/json"}
            if declared is not None:
                headers["Content-Length"]=str(declared)
            if origin:
                headers["Origin"]=f"http://127.0.0.1:{server.server_port}"
            try:
                client.request(method,route,None if data is None else json.dumps(data),headers)
                response=client.getresponse()
                body=response.read()
                if response.headers.get_content_type()=="application/json":
                    body=json.loads(body)
                return response.status,body
            finally:
                client.close()
        try:
            yield call
        finally:
            server.shutdown()
            thread.join()


class CueDesk(unittest.TestCase):
    def test_timing(self):
        result=plan(sample())
        self.assertEqual((result["frames"],result["runtime"]),(456,"00:00:19:00"))
        self.assertEqual(result["starts"][-1],"00:00:14:12")
        for rate in (24,25,30,50,60):
            self.assertEqual(timecode(rate*3600-1,rate),f"00:59:59:{rate-1:02d}")

    def test_boundaries(self):
        p=sample()
        for bad in [dict(p,fps=23.976),dict(p,shots=[]),dict(p,shots=p["shots"]*21),
                    dict(p,title=" "),dict(p,extra="x")]:
            with self.assertRaises(ValueError):
                plan(bad)
        for field,value in [("frames",True),("frames",0),("frames",216001),("frames",2.5),
                            ("done",1),("cue","x"*81),("note","x"*361),("camera",None)]:
            with self.assertRaises(ValueError):
                plan(dict(p,shots=[{**p["shots"][0],field:value}]))

    def test_browser_export_parity(self):
        p=sample()
        p["shots"][0].update(title=' =2+2',note='Wind, "gust"\ncut to sea',done=True)
        samples=[dict(p,fps=f) for f in (24,25,30,50,60)]
        code="""const {plan,csv}=require('./app.js');
          const rows=JSON.parse(require('fs').readFileSync(0,'utf8')).map(plan);
          console.log(JSON.stringify([rows,csv(rows[0])]));"""
        raw=subprocess.check_output(["node","-e",code],cwd=HERE,input=json.dumps(samples).encode())
        results,export=json.loads(raw)
        self.assertEqual(results,list(map(plan,samples)))
        rows=list(csv.reader(io.StringIO(export)))
        self.assertEqual(len(rows),7)
        self.assertEqual(rows[1][5],"'=2+2")
        self.assertEqual(rows[1][-2:], [p["shots"][0]["note"],"Yes"])

    def test_versions_survive_restart(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"versions.sqlite3"
            with serving(path) as call:
                self.assertIn(b"Cue Desk",call(route="/")[1])
                code,a=call("POST",data=sample())
                self.assertEqual(code,201)
                _,b=call("POST",data=dict(sample(),title="Revised cut"))
                self.assertNotEqual(a["id"],b["id"])
            route="/api/versions/"+a["id"]
            with serving(path) as call:
                self.assertEqual([r["title"] for r in call()[1]],["Revised cut","The last crossing"])
                self.assertEqual(call(route=route),(200,plan(sample())))
                self.assertEqual(call("DELETE",route,origin=False)[0],403)
                self.assertEqual(call("DELETE",route)[0],200)
                self.assertEqual(call(route=route)[0],404)
                self.assertEqual(call()[1],[{"id":b["id"],"title":"Revised cut"}])

    def test_archive_limits(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"test.db"
            with serving(path) as call:
                self.assertEqual(call("POST",data=sample(),origin=False)[0],403)
                self.assertEqual(call("POST",data=dict(sample(),fps=0))[0],400)
                self.assertEqual(call("POST",declared=524289)[0],413)
                self.assertEqual(call(),(200,[]))
                with sqlite3.connect(path) as db:
                    db.executemany("INSERT INTO versions VALUES (?, ?, ?)",
                                   [(str(i),"Cut","{}") for i in range(100)])
                db.close()
                self.assertEqual(call("POST",data=sample())[0],409)


if __name__=="__main__":
    unittest.main()
