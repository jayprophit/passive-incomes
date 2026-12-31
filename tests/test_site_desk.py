"""Run the delivered Site Desk models, imports and archive services."""
from copy import deepcopy
import csv
from datetime import date, timedelta
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile
from test_fieldlab import running, call

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts/sitedesk"))
import make_desk as desk
from sheets import JOBS, REPORTS, PEOPLE, ASSETS, BUNDLE, DIARY, HIRE
from validation import validate

FILES={k:ROOT/desk.paths(k)[0] for k in desk.EDITIONS}
API="/api/snapshots"


def node(oid,task,inputs=None):
    with ZipFile(FILES[oid]) as z:
        html=z.read("index.html").decode()
    spec=re.search(r'id="spec">(.*?)</script>',html).group(1)
    models,sep,_=html.partition("<script>\n")[2].partition("const $=id=>")
    if not sep:
        raise ValueError("Page controller missing")
    source=models+"\nconst spec="+spec+", m=siteDesk(spec), d=m.verify(spec.example), input="+json.dumps(inputs)+";\n"+task
    result=subprocess.run(["node","-"],input=source,text=True,capture_output=True,timeout=20)
    if result.returncode:
        raise AssertionError(result.stderr[-1700:])
    return json.loads(result.stdout)


def invalid():
    src=desk.configuration(BUNDLE)["example"]
    for k,i,key,value in [
        (JOBS,0,"day","2027-02-29"),(JOBS,0,"done","21"),(JOBS,0,"total","0"),
        (JOBS,0,"closed","2027-02-14"),(JOBS,0,"done","-1"),(JOBS,1,"id","j-41"),
        (JOBS,1,"done",6),(JOBS,0,"owner","unknown owner"),(JOBS,0,"unit","a\nb"),
        (REPORTS,0,"result","Done"),(REPORTS,2,"result",""),(REPORTS,1,"kind","Other"),
        (REPORTS,0,"due","2026-01-01"),(REPORTS,1,"detail","x"*501),(REPORTS,2,"closed","2027-02-12"),
        (PEOPLE,1,"day","2026-01-10"),(PEOPLE,0,"course",""),(PEOPLE,0,"proof","A\u202e1"),
        (ASSETS,1,"day","2026-11-02"),(ASSETS,1,"due","2026-12-31"),(ASSETS,2,"unexpected",True)]:
        x=deepcopy(src)
        x["sheets"][k][i][key]=value
        yield x
    for k,v in [("ref","h-1"),("quantity",True),("returned","2025-02-01"),("due",""),
                ("issued","2027-02-30"),("notes","Unexpected key"),("item","")]:
        x=deepcopy(src)
        x["hires"][1][k]=v
        yield x
    for k,v in [("sample",1),("review","2027-04-31"),("sheets",{}),("ref",""),("format","site-desk/9")]:
        yield {**src,k:v}
    x=deepcopy(src)
    x["sheets"][JOBS]=[dict(src["sheets"][JOBS][0],id="X"+str(i)) for i in range(151)]
    yield x


class SiteDesk(unittest.TestCase):
    def test_original_zips_source_and_pdf_provenance(self):
        manifest=json.loads((desk.PROOF/"batch-sitedesk-manifest.json").read_bytes())
        proof=json.loads((desk.PROOF/"batch-sitedesk-native-tests.json").read_bytes())
        self.assertEqual(proof["artifacts"],manifest["files"])
        self.assertEqual(set(manifest["files"]),{desk.paths(k)[0] for k in FILES})
        self.assertEqual(manifest["adapter_sources"],{p:desk.meta((ROOT/p).read_bytes()) for p in desk.TOOLS.values()})
        for oid,path in FILES.items():
            with self.subTest(edition=oid),ZipFile(path) as z:
                zp,pp=desk.paths(oid)
                pdf=(ROOT/pp).read_bytes()
                self.assertIn(b"/AcroForm",pdf)
                self.assertEqual(desk.meta(pdf),manifest["forms"][pp])
                rec=proof["editions"][oid]
                self.assertEqual(rec["pdf_sha256"],desk.meta(pdf)["sha256"])
                self.assertEqual(rec["fields_saved_and_reopened"],{BUNDLE:90,JOBS:25,REPORTS:23,PEOPLE:21,ASSETS:21}[oid])
                members=desk.sources(oid)
                members[Path(pp).name]=pdf
                pins=desk.components(oid)
                members.update({name:(ROOT/rel).read_bytes() for name,rel in pins.items()})
                self.assertEqual(len(pins),6 if oid==BUNDLE else 0)
                self.assertIsNone(z.testzip())
                self.assertEqual(sorted(z.namelist()),sorted([*members,"asset-manifest.json"]))
                self.assertEqual({k:z.read(k) for k in members},members)
                self.assertEqual(json.loads(z.read("asset-manifest.json")),
                                 {"opportunity":oid,"version":"1","members":{k:desk.meta(v) for k,v in members.items()}})
                self.assertEqual(manifest["files"][zp],{**desk.meta(path.read_bytes()),"member_count":len(members)+1,
                                                        "components":pins})
                self.assertEqual(node(oid,"console.log(JSON.stringify(d))"),json.loads(z.read("example.json")))

    def test_time_windows_and_history(self):
        dates=[str(date(2027,2,15)+timedelta(days=i)) for i in range(-40,41)]
        got=node(BUNDLE,r"""
          const assert=require('node:assert/strict');
          const stats=k=>m.report(d,k).metrics.map(pair=>pair[1]);
          assert.deepEqual(stats("OP-201"),[1,1,0,0]);
          assert.deepEqual(stats("OP-196"),[2,1,1,0]);
          assert.deepEqual(stats("OP-202"),[2,0,1,0]);
          assert.deepEqual(stats("OP-203"),[2,1,0,1]);
          const x=m.report(d,"OP-201").lines.find(x=>x.r.id==="J-41");
          assert.deepEqual(x.values,["Overdue","60%","8","2","3","1"]);
          const old={...d,review:"2027-01-08"};
          assert.equal(m.report(old,"OP-202").lines.find(x=>x.r.id==="T-2").state,"Later entry");
          assert.equal(m.report(old,"OP-202").lines.find(x=>x.r.id==="T-1").state,"Within 7 days");
          const reduced=m.change(d,"OP-203",1,null);
          assert.equal(m.report(reduced,"OP-203").lines.find(x=>x.r.id==="M-1").state,"Overdue");
          const row={...d.sheets["OP-202"][1],person:"p7",course:"c-1"};
          assert.equal(m.report(m.change(d,"OP-202",1,row),"OP-202").metrics[0][1],2);
          const changed=m.change(d,"OP-201",0,{...x.r,id:"J-51"});
          assert.equal(m.report(changed,"OP-201").notices.filter(s=>s.startsWith("Unmatched")).length,4);
          console.log(JSON.stringify(input.map(day=>{
            const doc=m.verify({...d,review:day});
            const line=m.report(doc,"OP-202").lines.find(x=>x.r.person==="P9");
            return [line.state,line.soon,line.values[1]];
          })));
        """,dates)
        for day,result in zip(dates,got,strict=True):
            delta=(date(2027,2,15)-date.fromisoformat(day)).days
            state="Overdue" if delta<0 else "Due today" if delta==0 else "Within 7 days" if delta<=7 else "Later"
            self.assertEqual(result,[state,delta<=7,str(delta)])
        print("Site Desk checked",len(dates),"review dates and reminder boundaries")

    def test_original_backup_interoperability_and_quoted_export(self):
        out=node(BUNDLE,r"""
          const assert=require("node:assert/strict");
          const [diary,hire]=input;
          const draft=m.diary(SiteDiary.backup(diary.record));
          assert.equal(draft.detail,diary.record.handover);
          assert.equal(draft.job,"J-41");
          assert.throws(()=>m.diary(SiteDiary.backup({...diary.record,handover:"A".repeat(501)})));
          assert.equal(m.diary(SiteDiary.backup({...diary.record,handover:""})).kind,"Progress");
          const extra={...hire.records[0],ref:"H-3",state:"planned",issued:""};
          const backup=HireBoard.backup([{...hire.records[0],notes:"not retained"},extra,
            {...hire.records[1],state:"returned",returned:"2027-02-15"}]);
          const h=m.hire(d,backup);
          assert.equal(h.hires.length,2);
          assert.ok(!JSON.stringify(h).includes("not retained"));
          assert.equal(m.report(h,"OP-201").notices.length,1);
          assert.equal(m.report({...h,review:"2027-02-14"},"OP-201").notices.length,2);
          assert.deepEqual(m.hire(h,backup),h);
          assert.throws(()=>m.hire(h,SiteDiary.backup(diary.record)));
          assert.throws(()=>m.diary(backup));
          const row={...d.sheets["OP-196"][0],detail:'=A1,"quote"'};
          console.log(JSON.stringify(m.csv(m.change(d,"OP-196",0,row),"OP-196",true)));
        """,[DIARY,HIRE])
        rows=list(csv.reader(io.StringIO(out)))
        self.assertEqual(len(rows),3)
        self.assertIn("'=A1,\"quote\"",rows[1])
        self.assertEqual({r[3] for r in rows[1:]},{"R-1","R-2"})

    def test_dual_validation_rejects_invalid_documents(self):
        cases=list(invalid())
        values=node(BUNDLE,"console.log(JSON.stringify(input.map(x=>{try{m.verify(x);return 1}catch(e){return 0}})))",cases)
        self.assertEqual(values,[0]*len(cases))
        for i,doc in enumerate(cases):
            with self.assertRaises(ValueError,msg=str(i)):
                validate(doc,desk.configuration(BUNDLE))
        print("Site Desk rejected",len(cases),"invalid documents in both validators")

    def test_archive_write_and_recovery_in_all_editions(self):
        for oid,path in FILES.items():
            with self.subTest(edition=oid),tempfile.TemporaryDirectory() as tmp,ZipFile(path) as z:
                for name in ("server.py","forms.json","index.html","validation.py"):
                    z.extract(name,tmp)
                doc=json.loads(z.read("example.json"))
                with running(tmp) as address:
                    self.assertEqual(call(address,"/"),(200,z.read("index.html")))
                    self.assertEqual(call(address,API,doc,Origin="null")[0],403)
                    self.assertEqual(call(address,API,doc,Host="example.invalid")[0],403)
                    self.assertEqual(call(address,API,doc,**{"Content-Type":"text/plain"})[0],415)
                    other=JOBS if oid==BUNDLE else BUNDLE
                    self.assertEqual(call(address,API,desk.configuration(other)["example"])[0],422)
                    if oid==BUNDLE:
                        for bad in invalid():
                            self.assertEqual(call(address,API,bad)[0],422)
                    self.assertEqual(call(address,API),(200,[]))
                    self.assertEqual(call(address,API,doc),(201,{"id":1}))
                    self.assertEqual(call(address,API,{**doc,"ref":"Revision"}),(201,{"id":2}))
                with running(tmp) as address:
                    self.assertEqual([r["ref"] for r in call(address,API)[1]],["Revision","Demo-41"])
                    self.assertEqual(call(address,API+"/1"),(200,doc))
                    self.assertEqual(call(address,"/SiteDesk.sqlite3")[0],404)
