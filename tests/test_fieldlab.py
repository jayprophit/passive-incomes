"""Validate original package bytes, drawing geometry and the actual extracted archive service."""
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET
import zipfile

ROOT=Path(__file__).resolve().parents[1]
EVIDENCE=ROOT/"products/evidence"
MAN=json.loads((EVIDENCE/"batch-fieldlab-manifest.json").read_bytes())["files"]
FILES={(ROOT/p).parent.name:ROOT/p for p in MAN}
sys.path.insert(0,str(ROOT/"scripts/fieldlab"))
import build as fieldbuild

DATA={"OP-096":["Cress","A & B","Rocket","Basil","Mint","<tag>"],
      "OP-105":{"span":180,"sample":False,"drops":[0,None,4,12,8,10,6,7,5]}}


def envelope(code):
    return {"product":code,"version":1,"data":DATA[code]}


@contextmanager
def running(folder):
    proc=subprocess.Popen([sys.executable,"server.py","--port","0"],cwd=folder,
                          stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    try:
        address=proc.stdout.readline().strip()
        if not address.startswith("http://127.0.0.1:"):
            raise RuntimeError(address)
        yield address
    finally:
        proc.terminate()
        proc.wait(timeout=8)
        proc.stdout.close()


def call(base, path="/api/projects", data=None, **headers):
    h={"Content-Type":"application/json","Origin":base,**headers}
    body=None if data is None else json.dumps(data).encode()
    req=Request(base+path,data=body,headers=h)
    try:
        with urlopen(req,timeout=5) as response:
            raw=response.read()
            return response.status,raw if path=="/" else json.loads(raw)
    except HTTPError as e:
        e.close()
        return e.code,None


class FieldLab(unittest.TestCase):
    def test_zip_integrity_and_current_sources(self):
        self.assertEqual(set(FILES),set(DATA))
        report=json.loads((EVIDENCE/"batch-fieldlab-native-tests.json").read_bytes())
        self.assertEqual(report["artifacts"],MAN)
        for code,path in FILES.items():
            meta=MAN[path.relative_to(ROOT).as_posix()]
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),meta["sha256"])
            self.assertEqual(path.stat().st_size,meta["bytes"])
            with zipfile.ZipFile(path) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(len(z.namelist()),meta["member_count"])
                source=fieldbuild.parts(code)
                pdf="Plotmarks.pdf" if code=="OP-096" else "Paper-Bridge-Lab.pdf"
                self.assertCountEqual(z.namelist(),[*source,pdf,"asset-manifest.json"])
                self.assertTrue(z.read(pdf).startswith(b"%PDF-"))
                preview=path.with_name(pdf)
                self.assertEqual(preview.read_bytes(),z.read(pdf))
                index=json.loads((EVIDENCE/"batch-fieldlab-manifest.json").read_bytes())["previews"]
                self.assertEqual(index[preview.relative_to(ROOT).as_posix()],fieldbuild.digest(z.read(pdf)))
                self.assertEqual(len(report["checks"][code]["pdf"]),2 if code=="OP-096" else 3)
                for name,expected in source.items():
                    self.assertEqual(z.read(name),expected,name)
                inventory=json.loads(z.read("asset-manifest.json"))
                self.assertEqual(inventory["opportunity"],code)
                self.assertEqual(inventory["members"],{n:fieldbuild.digest(z.read(n)) for n in [*source,pdf]})

    def test_marker_profiles_on_actual_sheet(self):
        with zipfile.ZipFile(FILES["OP-096"]) as z:
            sheet=ET.fromstring(z.read("profiles/sheet.svg"))
            self.assertEqual(sheet.get("viewBox"),"0 0 210 148")
            outlines=sheet.findall(".//{*}polygon")
            self.assertEqual(len(outlines),6)
            boxes=[]
            for elem,dim in zip(outlines,[(26,130)]*3+[(44,86)]*2+[(90,34)]):
                pts=[tuple(map(int,p.split(","))) for p in elem.get("points").split()]
                xs,ys=zip(*pts)
                self.assertEqual((max(xs)-min(xs),max(ys)-min(ys)),dim)
                self.assertTrue(0<min(xs) and max(xs)<210 and 0<min(ys) and max(ys)<148)
                for l,t,r,b in boxes:
                    self.assertTrue(max(xs)<l or min(xs)>r or max(ys)<t or min(ys)>b)
                boxes.append((min(xs),min(ys),max(xs),max(ys)))
            hole,=sheet.findall(".//{*}circle")
            self.assertEqual([int(hole.get(k)) for k in ("cx","cy","r")],[119,121,3])
            dxf=z.read("profiles/sheet.dxf").decode("ascii").splitlines()
            pairs=list(zip(dxf[::2],dxf[1::2]))
            self.assertEqual(pairs.count(("0","LWPOLYLINE")),6)
            self.assertEqual(pairs.count(("0","CIRCLE")),1)
            self.assertEqual(pairs[pairs.index(("9","$INSUNITS"))+1],("70","4"))

    def test_actual_http_and_archive_restart(self):
        for code,path in FILES.items():
            with self.subTest(code=code), tempfile.TemporaryDirectory() as tmp:
                with zipfile.ZipFile(path) as z:
                    for name in ("index.html","server.py","product.txt"):
                        z.extract(name,tmp)
                doc=envelope(code)
                with running(tmp) as base:
                    self.assertEqual(call(base,"/"),(200,(Path(tmp)/"index.html").read_bytes()))
                    self.assertEqual(call(base),(200,[]))
                    self.assertEqual(call(base,data=doc),(201,{"id":1}))
                    self.assertEqual(call(base,data=doc),(201,{"id":2}))
                    self.assertEqual([r["id"] for r in call(base)[1]],[2,1])
                    self.assertEqual(call(base,"/api/projects/1"),(200,doc))
                    self.assertEqual(call(base,"/api/projects/3")[0],404)
                    self.assertEqual(call(base,"/server.py")[0],404)
                    self.assertEqual(call(base,"/"+code+".sqlite3")[0],404)
                with running(tmp) as base:
                    self.assertEqual(call(base,"/api/projects/2"),(200,doc))

    def test_invalid_data_and_foreign_requests_not_saved(self):
        for code,path in FILES.items():
            with self.subTest(code=code), tempfile.TemporaryDirectory() as tmp:
                with zipfile.ZipFile(path) as z:
                    for name in ("server.py","product.txt"):
                        z.extract(name,tmp)
                doc=envelope(code)
                with running(tmp) as base:
                    invalid=[None,{},[],True,["x"*19]*6,["\x00"]*6,
                             {**DATA["OP-105"],"drops":[False]*9},
                             {**DATA["OP-105"],"span":90},
                             {**DATA["OP-105"],"drops":[101]*9}]
                    for data in invalid:
                        self.assertEqual(call(base,data={**doc,"data":data})[0],422)
                    self.assertEqual(call(base,data={**doc,"version":True})[0],422)
                    self.assertEqual(call(base,data=envelope(next(c for c in FILES if c!=code)))[0],422)
                    self.assertEqual(call(base,data=doc,Origin="https://example.invalid")[0],403)
                    self.assertEqual(call(base,Host="example.invalid")[0],403)
                    self.assertEqual(call(base,data="x"*8200)[0],413)
                    self.assertEqual(call(base,data=doc,**{"Content-Type":"text/plain"})[0],415)
                    self.assertEqual(call(base),(200,[]))
