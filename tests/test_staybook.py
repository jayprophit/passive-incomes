"""Unpack all six editions. Exercise the delivered JavaScript and real loopback services."""
from calendar import monthrange
from collections import Counter
from copy import deepcopy
import csv
from datetime import date,timedelta
from decimal import Decimal, ROUND_HALF_UP
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

from test_fieldlab import call, running

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts/staybook"))
import make_staybook as sb

FILES = {k:ROOT/sb.paths(k)[0] for k in sb.EDITIONS}
ENDPOINT = "/api/snapshots"


def node(code, task, payload=None):
    """Run the calculation part of the delivered script, without a synthetic DOM."""
    with ZipFile(FILES[code]) as z:
        page = z.read("index.html").decode()
    spec = re.search(r'id="spec">(.*?)</script>',page).group(1)
    script = page.split("<script>\n",1)[1].split("</script>",1)[0]
    model, sep, _ = script.partition("const $=id=>")
    if not sep:
        raise ValueError("Missing page controller")
    source = model+"\nconst m=stayModel("+spec+"), doc=m.fresh(true), input="+json.dumps(payload)+";\n"+task
    proc = subprocess.run(["node","-"],input=source,text=True,capture_output=True,timeout=15)
    if proc.returncode:
        raise AssertionError(proc.stderr[-1600:])
    return json.loads(proc.stdout)


def charge_vectors():
    """Count nights one by one and use Python Decimal instead of JS date and integer formulas."""
    rates = ["0.01","0.14","1.99","870.00","999999.99"]
    spans = [(date(y,m,d),n) for y in (1900,2000,2027,2028,2100)
             for m,d in ((2,27),(3,29),(12,31)) for n in (1,5,27,61)]
    spans += [(date(2028,1,1),3660),(date(2027,4,1),15),(date(2199,12,30),1)]
    for idx,(start,n) in enumerate(spans):
        for basis in ("Night","Seven nights","Calendar month"):
            value = rates[idx%len(rates)]
            if start==date(2027,4,1):
                value = "0.01"  # exactly half a penny in April
            def part(count,divisor):
                return int((Decimal(value)*100*count/divisor).quantize(Decimal(1),rounding=ROUND_HALF_UP))
            if basis=="Calendar month":
                dates = [start+timedelta(days=i) for i in range(n)]
                months = Counter((d.year,d.month) for d in dates)
                expected = sum(part(days,monthrange(*m)[1]) for m,days in months.items())
            else:
                expected = part(n,7 if basis=="Seven nights" else 1)
            yield ({"id":"S01","day":str(start),"until":str(start+timedelta(days=n)),
                    "basis":basis,"rate":value}, [n,expected])


def rejected():
    base = sb.example(sb.SUITE)
    for code,index,field,value in [
        ("OP-212",0,"day","2027-02-29"), ("OP-212",0,"until","2028-02-27"),
        ("OP-212",0,"until","2040-10-01"), ("OP-212",0,"rate","1e3"),
        ("OP-212",0,"rate","00.11"), ("OP-212",0,"basis","Month"),
        ("OP-213",0,"after",""), ("OP-213",1,"end","2026-02-10"),
        ("OP-213",2,"review","Resolved"), ("OP-213",0,"area","A\nB"),
        ("OP-214",2,"qty","3"), ("OP-214",0,"time","24:00"),
        ("OP-214",2,"holder","H2"), ("OP-214",2,"day","2028-02-25"),
        ("OP-215",0,"outcome",""), ("OP-215",1,"review","2028-01-10"),
        ("OP-215",1,"closed","2028-03-04"), ("OP-215",1,"owner","=1+2"),
        ("OP-216",1,"id","s01"), ("OP-216",0,"amount",42),
        ("OP-216",0,"amount","0.00"), ("OP-216",0,"amount","0.005"),
        ("OP-216",0,"amount","-15"), ("OP-216",0,"amount","10000000000")]:
        doc = deepcopy(base)
        doc["sheets"][code][index][field] = value
        yield doc
    for key,val in [("format","staybook/2"),("extra",False),("sample",1),("ref",""),
                    ("currency","XYZ"),("sheets",{})]:
        yield {**base,key:val}
    clash = deepcopy(base)
    clash["sheets"]["OP-214"][2].update(day="2028-02-27",time="14:00",item="fob",holder="h1")
    yield clash
    over = deepcopy(base)
    over["sheets"]["OP-212"] = [dict(base["sheets"]["OP-212"][0],id="S"+str(i)) for i in range(151)]
    yield over


class Staybook(unittest.TestCase):
    def test_archives_sources_pdfs_and_pins(self):
        manifest = json.loads((sb.EVIDENCE/"batch-staybook-manifest.json").read_bytes())
        report = json.loads((sb.EVIDENCE/"batch-staybook-native-tests.json").read_bytes())
        self.assertEqual(report["artifacts"],manifest["files"])
        self.assertEqual(set(manifest["files"]),{sb.paths(k)[0] for k in sb.EDITIONS})
        self.assertEqual(set(manifest["previews"]),{sb.paths(k)[1] for k in sb.EDITIONS})
        pins = {k:{"path":sb.paths(k)[0],"sha256":sb.fingerprint(FILES[k].read_bytes())["sha256"]}
                for k in sb.SPECS}
        self.assertEqual(pins,manifest["combined_sources"])
        for code,path in FILES.items():
            zp,pp = sb.paths(code)
            pdf = (ROOT/pp).read_bytes()
            self.assertTrue(pdf.startswith(b"%PDF-") and b"/AcroForm" in pdf)
            self.assertEqual(sb.fingerprint(pdf),manifest["previews"][pp])
            record = report["editions"][code]
            self.assertEqual(record["pdf_sha256"],manifest["previews"][pp]["sha256"])
            self.assertEqual(record["field_values_saved_and_reopened"],
                             sum(46 if k=="OP-212" else 45 for k in sb.config(code)["forms"]))
            with ZipFile(path) as z:
                members = sb.source_members(code)
                members[Path(pp).name] = pdf
                self.assertIsNone(z.testzip())
                self.assertEqual(sorted(z.namelist()),sorted([*members,"asset-manifest.json"]))
                self.assertEqual(manifest["files"][zp],{**sb.fingerprint(path.read_bytes()),
                                                       "member_count":len(z.namelist())})
                self.assertEqual({k:z.read(k) for k in members},members)
                self.assertEqual(json.loads(z.read("asset-manifest.json")),
                                 {"edition":code,"format":"staybook/1",
                                  "components":pins if code==sb.SUITE else {},
                                  "members":{k:sb.fingerprint(v) for k,v in members.items()}})
            self.assertEqual(node(code,"console.log(JSON.stringify(doc))"), sb.example(code))

    def test_charge_comparison(self):
        rows, expected = zip(*charge_vectors())
        task = """console.log(JSON.stringify(input.map(row=>{
          const d=m.change(m.fresh(),"OP-212",-1,row);
          const {nights,amount}=m.charge(d.sheets["OP-212"][0]);return [nights,amount];})));"""
        actual = node("OP-212",task,rows)
        self.assertEqual(actual,list(expected))
        print("Staybook calendar, week and night comparisons",len(actual))

    def test_statements_checks_handover_and_export(self):
        result = node(sb.SUITE,r"""
          const assert=require("node:assert/strict");
          const metrics=k=>m.report(doc,"OP-"+k).metrics.map(x=>x[1]);
          assert.deepEqual(metrics(212),["GBP 146.13",5,1]);
          assert.deepEqual(metrics(213),[1,1,3]);
          assert.deepEqual(metrics(214),[1,3,2]);
          assert.deepEqual(metrics(215),[1,1,"2028-03-04"]);
          assert.deepEqual(metrics(216),["GBP 40.00","146.13","100.00","6.13"]);
          assert.deepEqual(m.report(doc,"OP-214").details,["Fob · H1 · 1 out"]);
          assert.throws(()=>m.change(doc,"OP-214",0,null));
          assert.throws(()=>m.transfer(doc,0));
          const stay=doc.sheets["OP-212"][0];
          const changed=m.change(doc,"OP-212",0,{...stay,until:"2028-03-04"});
          assert.equal(m.differences(changed).length,1);
          assert.equal(m.differences(doc).length,0);
          assert.equal(m.report(changed,"OP-212").metrics[0][1],"GBP 174.19");
          assert.equal(m.report(changed,"OP-216").metrics[0][1],"GBP 40.00");
          const moved=m.transfer(m.change(m.fresh(),"OP-212",-1,stay),0);
          assert.equal(moved.sheets["OP-216"][0].amount,"146.13");
          const credit=m.change(doc,"OP-216",-1,{id:"P2",day:"2028-03-06",kind:"Payment",note:"Extra",amount:"45"});
          assert.deepEqual(m.report(credit,"OP-216").metrics[0],["Credit","GBP 5.00"]);
          const entry=doc.sheets["OP-216"][0];
          const safe=m.change(doc,"OP-216",0,{...entry,note:'=A1,"B"'});
          console.log(JSON.stringify(m.csv(safe,"OP-216")));
        """)
        rows = list(csv.reader(io.StringIO(result)))
        self.assertEqual(rows[1][:3],["Practice","Quay-4","GBP"])
        self.assertIn("'=A1,\"B\"",rows[1])
        self.assertEqual(rows[-1][-2:],["-6.13","40.00"])

    def test_invalid_files_refused_by_browser_model_and_archive(self):
        bad = list(rejected())
        got = node(sb.SUITE,"""console.log(JSON.stringify(input.map(d=>{
                  try{m.verify(d);return true}catch(e){return false}})))""",bad)
        self.assertEqual(got,[False]*len(bad))
        with tempfile.TemporaryDirectory() as root:
            with ZipFile(FILES[sb.SUITE]) as z:
                for name in ("server.py","forms.json","index.html"):
                    z.extract(name,root)
            with running(root) as base:
                for idx,payload in enumerate(bad):
                    self.assertEqual(call(base,ENDPOINT,payload)[0],422,idx)
                self.assertEqual(call(base,ENDPOINT),(200,[]))
        print("Staybook invalid file cases refused by both validators",len(bad))

    def test_version_history_survives_restart_for_every_edition(self):
        for code,path in FILES.items():
            with self.subTest(code=code), tempfile.TemporaryDirectory() as root:
                with ZipFile(path) as z:
                    for name in ("server.py","forms.json","index.html"):
                        z.extract(name,root)
                    example = json.loads(z.read("example.json"))
                with running(root) as base:
                    self.assertEqual(call(base,"/"),(200,(Path(root)/"index.html").read_bytes()))
                    self.assertEqual(call(base,ENDPOINT,example,Origin="null")[0],403)
                    self.assertEqual(call(base,ENDPOINT,Host="test.invalid")[0],403)
                    self.assertEqual(call(base,ENDPOINT,example,**{"Content-Type":"text/plain"})[0],415)
                    other = "OP-212" if code==sb.SUITE else sb.SUITE
                    self.assertEqual(call(base,ENDPOINT,sb.example(other))[0],422)
                    self.assertEqual(call(base,ENDPOINT,example),(201,{"id":1}))
                    self.assertEqual(call(base,ENDPOINT,{**example,"ref":"Quay-5"}),(201,{"id":2}))
                with running(root) as base:
                    self.assertEqual([x["ref"] for x in call(base,ENDPOINT)[1]],["Quay-5","Quay-4"])
                    self.assertEqual(call(base,ENDPOINT+"/1"),(200,example))
                    self.assertEqual(call(base,ENDPOINT+"/3")[0],404)
                    self.assertEqual(call(base,"/Staybook.sqlite3")[0],404)
