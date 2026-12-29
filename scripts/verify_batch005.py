#!/usr/bin/env python3
"""Independent expected results and adverse cases for 31 original packages."""
import csv, io, json, subprocess, sys, tempfile, zipfile
from pathlib import Path
from build_batch005 import ROOT,PACKAGES,archive
from verify_batch004 import Structure
CHECKS=[]
def check(name,ok):
    if not ok:raise AssertionError(name)
    CHECKS.append({"name":name,"result":"PASS"})
def run(name,folder,args,success=True,contains=None):
    r=subprocess.run(args,cwd=folder,text=True,capture_output=True,timeout=45)
    if (r.returncode==0)!=success or (contains is not None and contains not in r.stdout+r.stderr):raise AssertionError(f"{name}: {r.returncode}\n{r.stdout}\n{r.stderr}")
    check(name,True);return r.stdout
def edit(path,column,value):
    old=path.read_text();rows=list(csv.reader(io.StringIO(old)));rows[1][rows[0].index(column)]=value
    with path.open("w",newline="") as f:csv.writer(f).writerows(rows)
    return old
EXPECTED={
 "OP-746":{"nominal_redemption_by_currency_date":"500"},
 "OP-749":{"expected_by_due_date":"15","received_by_due_date":"0"},
 "OP-750":{"gross_consideration":"25.0","recorded_fees":"1"},
 "OP-752":{"contribution_by_account_period_currency":"50"},
 "OP-756":{"budget":"200","quotes":"180","paid":"0"},
 "OP-757":{"evidence_status_by_area":"1"},
 "OP-760":{"evidence_completion_by_area":"1"},
 "OP-764":{"recorded_cost_by_currency_type":"20"},
 "OP-765":{"research_risks":"1"},
 "OP-766":{"questions_by_deal_state":"1"},
 "OP-767":{"observed_outcomes":"0"},
 "OP-777":{"brief_completion":"1"},
 "OP-778":{"campaign_review_status":"1"},
 "OP-779":{"attendance_by_tier_state":"0"},
 "OP-781":{"planned_minutes_by_module_rights":"15"},
 "OP-782":{"quoted_item_cost":"12","quoted_freight":"4"},
 "OP-783":{"order_count_by_state":"1","recorded_supplier_cost":"10"},
 "OP-788":{"estimated_cost_by_due_currency":"12"},
 "OP-789":{"gross":"50","deductions":"5","cash_received":"0"},
 "OP-790":{"delivery_states":"1"},
 "OP-791":{"step_review_status":"1"},
 "OP-792":{"test_sample_size":"0","test_observed_success":"0"},
 "OP-793":{"rights_review_status":"1"},
}
def verify():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        for oid,(name,desc,files) in PACKAGES.items():
            artifact=ROOT/"products"/oid/f"{oid}_{name}.zip";d=root/oid;d.mkdir()
            check(oid+" deterministic package",artifact.read_bytes()==archive(files))
            with zipfile.ZipFile(artifact) as z:
                check(oid+" exact and healthy ZIP",z.testzip() is None and sorted(z.namelist())==sorted(files))
                check(oid+" safe paths and licence",all(not Path(n).is_absolute() and ".." not in Path(n).parts and "\\" not in n for n in z.namelist()) and z.read("LICENSE.txt")== (ROOT/"LICENSE").read_bytes())
                z.extractall(d)
            for p in sorted(d.rglob("*.py")):
                compile(p.read_text(),p.name,"exec");check(oid+" Python syntax "+p.name,True)
            if (d/"index.html").is_file():
                raw=(d/"index.html").read_text();parser=Structure();parser.feed(raw)
                check(oid+" semantic input associations",parser.lang and len(parser.ids)==len(set(parser.ids)) and all(l in parser.ids for l in parser.labels))
                for i,script in enumerate(parser.scripts):
                    f=d/f"parse-{i}.cjs";f.write_text(script);run(oid+" inline JavaScript syntax",d,["node","--check",str(f)])
                model=(d/"model.cjs").read_text().split("\nmodule.exports")[0]
                check(oid+" browser/Node kernel parity",model in raw)
                n=len(json.loads((d/"cases.json").read_text()))
                run(oid+" independent scenario assertions",d,["node","test.cjs"],contains=f"{n} scenario cases passed")
                for i in range(n):check(oid+f" scenario case {i+1}",True)
            if (d/"schema.json").is_file():
                schema=json.loads((d/"schema.json").read_text())
                check(oid+" schema exact",set(schema)=={p.name for p in (d/"templates").glob("*.csv")}=={p.name for p in (d/"example").glob("*.csv")})
                actual=json.loads(run(oid+" valid linked examples",d,[sys.executable,"validate.py","example"]))
                check(oid+" nonempty examples",all(v==1 for v in actual.values()))
                actual=json.loads(run(oid+" blank records valid",d,[sys.executable,"validate.py","templates"]))
                check(oid+" blank row counts",all(v==0 for v in actual.values()))
                metrics=json.loads(run(oid+" grouped report",d,[sys.executable,"report.py","example"]))
                check(oid+" independently expected metric values",{k:v[0]["value"] for k,v in metrics.items()}==EXPECTED[oid])
                metrics_blank=json.loads(run(oid+" empty report",d,[sys.executable,"report.py","templates"]))
                check(oid+" no fabricated blank results",all(v==[] for v in metrics_blank.values()))
                target=d/"example"/next(iter(schema));old=target.read_text();target.write_text(old+old.splitlines(keepends=True)[1]);run(oid+" duplicate IDs rejected",d,[sys.executable,"validate.py","example"],False,"duplicate ID");target.write_text(old)
                related=next(k for k,v in schema.items() if v["refs"]);field=next(iter(schema[related]["refs"]));target=d/"example"/related
                old=edit(target,field,"MISSING");run(oid+" unresolved references rejected",d,[sys.executable,"validate.py","example"],False,"unresolved");target.write_text(old)
                numeric=next(((k,f) for k,v in schema.items() for f,t in v["fields"].items() if t in ("money","count")),None)
                if numeric:
                    target=d/"example"/numeric[0];old=edit(target,numeric[1],"-1");run(oid+" negative number rejected",d,[sys.executable,"validate.py","example"],False,"invalid number");target.write_text(old)
        for oid,filename,field,value,fragment in [
             ("OP-792","tests.csv","Observed_success","1","must not exceed"),
             ("OP-778","campaigns.csv","State","approved","requires permission"),
             ("OP-783","orders.csv","State","delivered","requires evidence"),
             ("OP-749","distributions.csv","State","received","requires evidence")]:
            d=root/oid;p=d/"example"/filename;old=edit(p,field,value)
            run(oid+" unsafe or contradictory state rejected",d,[sys.executable,"validate.py","example"],False,fragment);p.write_text(old)
        d=root/"OP-795";run("OP-795 five repurposing unit tests",d,[sys.executable,"-m","unittest","-v","test_repurpose.py"],contains="Ran 5 tests")
        run("OP-795 runnable local excerpt",d,[sys.executable,"repurpose.py","example.txt","draft.json","--max-chars","120"])
        draft=json.loads((d/"draft.json").read_text());check("OP-795 pending human approval",draft["approval"]=="pending" and len(draft["excerpt"])<=120 and len(draft["outline"])==2)
        run("OP-795 overwrite prevented",d,[sys.executable,"repurpose.py","example.txt","example.txt"],False,"must not overwrite")
    return CHECKS
if __name__=="__main__":print(json.dumps({"batch":"005","check_count":len(c:=verify()),"checks":c},indent=2))
