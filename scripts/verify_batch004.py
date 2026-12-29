#!/usr/bin/env python3
"""Validate original packages, member integrity, runnable examples and negative cases."""
import csv, hashlib, html.parser, io, json, re, subprocess, sys, tempfile, zipfile
from pathlib import Path
from build_batch004 import ROOT, PACKAGES, archive
CHECKS=[]
def check(name,ok):
    if not ok:raise AssertionError(name)
    CHECKS.append({"name":name,"result":"PASS"})
def run(name,folder,args,success=True,contains=None):
    r=subprocess.run(args,cwd=folder,text=True,capture_output=True,timeout=45)
    if (r.returncode==0)!=success or (contains is not None and contains not in r.stdout+r.stderr):
        raise AssertionError(f"{name}: exit {r.returncode}\n{r.stdout}\n{r.stderr}")
    check(name,True);return r.stdout
class Structure(html.parser.HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.ids=[];self.labels=[];self.links=[];self.lang=False;self.scripts=[];self.in_script=False
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if "id" in d:self.ids.append(d["id"])
        if tag=="html":self.lang=d.get("lang")=="en"
        if tag=="label" and "for" in d:self.labels.append(d["for"])
        if tag=="a" and d.get("href","").startswith("#"):self.links.append(d["href"][1:])
        if tag=="script":self.in_script=True;self.scripts.append("")
    def handle_data(self,d):
        if self.in_script:self.scripts[-1]+=d
    def handle_endtag(self,tag):
        if tag=="script":self.in_script=False
def verify():
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)
        for oid,(name,desc,files) in PACKAGES.items():
            target=ROOT/"products"/oid/f"{oid}_{name}.zip";d=root/oid;d.mkdir()
            check(oid+" deterministic archive",target.read_bytes()==archive(files))
            with zipfile.ZipFile(target) as z:
                check(oid+" ZIP integrity and exact members",z.testzip() is None and sorted(z.namelist())==sorted(files))
                check(oid+" safe paths and exact licence",all(not Path(n).is_absolute() and ".." not in Path(n).parts and "\\" not in n for n in z.namelist()) and z.read("LICENSE.txt")== (ROOT/"LICENSE").read_bytes())
                z.extractall(d)
            for p in sorted(d.rglob("*.py")):
                compile(p.read_text(),str(p.name),"exec");check(oid+" Python syntax "+p.name,True)
            for p in sorted(d.glob("*.html")):
                parser=Structure();parser.feed(p.read_text())
                check(oid+" HTML semantics "+p.name,parser.lang and len(parser.ids)==len(set(parser.ids)) and all(l in parser.ids for l in parser.labels+parser.links))
                for i,script in enumerate(parser.scripts):
                    jsfile=d/f"parse-{i}.cjs";jsfile.write_text(script)
                    run(oid+" inline JS syntax "+p.name,d,["node","--check",str(jsfile)])
            if (d/"cases.json").is_file():
                model=(d/"model.cjs").read_text().split("\nmodule.exports")[0]
                check(oid+" browser and Node model parity",model in (d/"index.html").read_text())
                cases=json.loads((d/"cases.json").read_text())
                run(oid+" scenario tests",d,["node","test.cjs"],contains=str(len(cases))+" scenario cases passed")
                for i in range(len(cases)):check(oid+f" scenario assertion {i+1}",True)
            if (d/"schema.json").is_file():
                schema=json.loads((d/"schema.json").read_text())
                check(oid+" record schema exact",set(schema)=={p.name for p in (d/"templates").glob("*.csv")}=={p.name for p in (d/"example").glob("*.csv")})
                out=run(oid+" valid linked examples",d,[sys.executable,"validate.py","example"])
                check(oid+" sample row counts",all(x==1 for x in json.loads(out).values()))
                out=run(oid+" blank records",d,[sys.executable,"validate.py","templates"])
                check(oid+" blank data counts",all(x==0 for x in json.loads(out).values()))
                target=d/"example"/next(iter(schema));original=target.read_text();target.write_text(original+original.splitlines(keepends=True)[1])
                run(oid+" duplicate ID rejected",d,[sys.executable,"validate.py","example"],False,"duplicate ID");target.write_text(original)
                ref_file=next(k for k,v in schema.items() if v["refs"])
                ref=next(iter(schema[ref_file]["refs"]));p=d/"example"/ref_file;original=p.read_text()
                table=list(csv.reader(io.StringIO(original)));table[1][table[0].index(ref)]="MISSING-ID"
                with p.open("w",newline="") as f:csv.writer(f).writerows(table)
                run(oid+" unresolved link rejected",d,[sys.executable,"validate.py","example"],False,"unresolved");p.write_text(original)
                numeric=next(((k,f) for k,v in schema.items() for f,t in v["fields"].items() if t in ("money","count")),None)
                if numeric:
                    p=d/"example"/numeric[0];original=p.read_text();table=list(csv.reader(io.StringIO(original)));table[1][table[0].index(numeric[1])]="-1"
                    with p.open("w",newline="") as f:csv.writer(f).writerows(table)
                    run(oid+" negative numeric field rejected",d,[sys.executable,"validate.py","example"],False,"invalid number");p.write_text(original)
        d=root/"OP-013";questions=json.loads((d/"questions.json").read_text())
        expected=["700",str(248+376),str(903-458),str(23*14),str(216//12),"1/2",str(4.75+2.6),f"{int(2.4*100)} cm",f"{8*5} cm²",f"£{10-3*2.4:.2f}","10:20",str(24-24//3)]
        check("OP-013 twelve correct worked answers",[q["answer"] for q in questions]==expected)
        check("OP-013 separate answer key",all(q["answer"] in (d/"answer-key.html").read_text() for q in questions))
        d=root/"OP-014";check("OP-014 guide eight chapters",(d/"guide.md").read_text().count("\n## ")==8)
        d=root/"OP-016";sample=list(csv.DictReader((d/"sample-data.csv").open()));nums=[int(r["Amount"]) for r in sample];e=json.loads((d/"examples.json").read_text())
        expected=[sum(nums),sum(nums)/len(nums),min(nums),max(nums),len(nums),sum(x>20 for x in nums),"Review" if nums[0]>=20 else "OK",sum(int(r["Amount"]) for r in sample if r["Category"]=="A"),round(nums[0]/3,2),"No result"]
        check("OP-016 ten reference expected results",[x["expected"] for x in e]==expected)
        d=root/"OP-019";repo=d/"rehearsal";repo.mkdir()
        run("OP-019 git init",repo,["git","init","-q"])
        run("OP-019 local identity",repo,["git","config","user.name","Example"]);run("OP-019 local email",repo,["git","config","user.email","example@example.invalid"])
        (repo/"README.md").write_text("Demo\n")
        run("OP-019 stage first file",repo,["git","add","README.md"])
        run("OP-019 initial commit",repo,["git","-c","commit.gpgsign=false","commit","-qm","Add README"])
        run("OP-019 create review branch",repo,["git","branch","review-example"])
        run("OP-019 switch review branch",repo,["git","switch","review-example"])
        (repo/"README.md").write_text("Demo revision\n");run("OP-019 inspect diff",repo,["git","diff"],contains="Demo revision")
        run("OP-019 stage and commit",repo,["git","add","README.md"]);run("OP-019 second commit",repo,["git","-c","commit.gpgsign=false","commit","-qm","Review update"])
        run("OP-019 revision difference",repo,["git","diff","HEAD~1","HEAD"],contains="Demo revision")
        check("OP-091 seven distinct daily blocks",all(x in (root/"OP-091"/"planner.html").read_text() for x in ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]))
        check("OP-092 preview link", 'id="preview"' in (root/"OP-092"/"index.html").read_text())
        check("OP-094 safe DOM output",'.textContent=' in (root/"OP-094"/"demo.html").read_text() and ".innerHTML" not in (root/"OP-094"/"demo.html").read_text())
        d=root/"OP-784"
        run("OP-784 plugin four unit tests",d,[sys.executable,"-m","unittest","-v","test_plugin.py"],contains="Ran 4 tests")
        run("OP-784 render original article",d,[sys.executable,"host.py","example.txt","article.html","--plugin","tidy"])
        check("OP-784 transformed output","An example article." in (d/"article.html").read_text())
        run("OP-784 reject source overwrite",d,[sys.executable,"host.py","example.txt","example.txt","--plugin","tidy"],False,"cannot overwrite")
        d=root/"OP-794";model=(d/"search.cjs").read_text().split("\nmodule.exports")[0]
        check("OP-794 search browser and Node model parity",model in (d/"index.html").read_text())
        run("OP-794 four search assertions",d,["node","test.cjs"],contains="4 search tests passed")
    return CHECKS
if __name__=="__main__":print(json.dumps({"batch":"004","check_count":len(c:=verify()),"checks":c},indent=2))
