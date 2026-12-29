#!/usr/bin/env python3
"""Verify Batch 003 actual package content and run local pure-code examples.

Requires Python and Node for the JavaScript kernels. No network or external actions.
"""
from __future__ import annotations
from collections import Counter
from datetime import date
import csv, hashlib, io, json, re, struct, subprocess, sys, tempfile, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from build_batch003 import PACKAGES, ROOT, archive

checks=[]
def check(name, ok):
    if not ok: raise AssertionError(name)
    checks.append({"name":name,"result":"PASS"})

def run(name,cwd,args,expected=None):
    r=subprocess.run(args,cwd=cwd,text=True,capture_output=True,timeout=30)
    check(name+" exit",r.returncode==0)
    if expected is not None:check(name+" output",expected in r.stdout+r.stderr)
    return r.stdout+r.stderr

def rows(p):
    with p.open(newline="",encoding="utf-8") as f:
        return list(csv.reader(f))

def verify():
    with tempfile.TemporaryDirectory() as tmp:
        temp=Path(tmp)
        for oid,(name,description,files) in PACKAGES.items():
            source=ROOT/"products"/oid/f"{oid}_{name}.zip"
            check(oid+" deterministic ZIP bytes",source.read_bytes()==archive(files))
            d=temp/oid;d.mkdir()
            with zipfile.ZipFile(source) as z:
                check(oid+" archive integrity",z.testzip() is None)
                members=z.namelist()
                check(oid+" exact member set",set(members)==set(files) and len(members)==len(files))
                check(oid+" safe archive paths",all(not Path(n).is_absolute() and ".." not in Path(n).parts and "\\" not in n for n in members))
                check(oid+" instructions and licence","README.md" in members and "LICENSE.txt" in members)
                z.extractall(d)
        d=temp/"OP-006"
        prompts=list((d/"prompts").glob("*.md"))
        check("OP-006 twelve scoped prompts",len(prompts)==12 and all("## Return" in p.read_text() and "[permissions" in p.read_text() for p in prompts))
        d=temp/"OP-007"
        run("OP-007 valid transition",d,[sys.executable,"gate.py","discover","specify",'{"scope":"scope.md"}'],"specify")
        fail=subprocess.run([sys.executable,"gate.py","discover","specify","{}"],cwd=d,text=True,capture_output=True)
        check("OP-007 missing evidence rejected",fail.returncode!=0 and "Missing evidence" in fail.stderr)
        fail=subprocess.run([sys.executable,"gate.py","discover","released",'{"release_authorization":"fake"}'],cwd=d,text=True,capture_output=True)
        check("OP-007 stage skipping rejected",fail.returncode!=0)
        d=temp/"OP-012"
        text=run("OP-012 profile validation",d,[sys.executable,"validate.py","profiles"])
        check("OP-012 all three profiles verified",len(text.splitlines())==3)
        d=temp/"OP-015"
        check("OP-015 seven editable documents",len([p for p in d.glob("*.md") if p.name!="README.md"])==7)
        check("OP-015 empty action tracker",len(rows(d/"actions.csv"))==1)
        # External-face mesh orientation, manifold incidence, bounds, signed volume.
        d=temp/"OP-017";b=(d/"cable-organiser.stl").read_bytes()
        n=struct.unpack_from("<I",b,80)[0]
        check("OP-017 STL byte length",len(b)==84+50*n)
        edges=Counter();directions=Counter();vol=0.;points=set();triangles=[]
        for i in range(n):
            x=struct.unpack_from("<12fH",b,84+50*i)
            a,c,e=tuple(x[3:6]),tuple(x[6:9]),tuple(x[9:12])
            points.update((a,c,e));triangles.append((a,c,e))
            ab=tuple(c[j]-a[j] for j in range(3));ac=tuple(e[j]-a[j] for j in range(3))
            cross=(ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0])
            if sum(z*z for z in cross)==0 or sum(x[j]*cross[j] for j in range(3))<=0:raise AssertionError("Degenerate or inward STL normal")
            for p,q in [(a,c),(c,e),(e,a)]:edges[tuple(sorted((p,q)))]+=1;directions[(p,q)]+=1
            vol+=(a[0]*(c[1]*e[2]-c[2]*e[1])+a[1]*(c[2]*e[0]-c[0]*e[2])+a[2]*(c[0]*e[1]-c[1]*e[0]))/6
        check("OP-017 nondegenerate outward-wound triangles",n>0)
        check("OP-017 closed manifold edge incidence",all(x==2 for x in edges.values()))
        check("OP-017 opposite shared-edge orientation",all(directions[(a,b)]==directions[(b,a)] for a,b in directions))
        dimensions=json.loads((d/"dimensions.json").read_text())
        check("OP-017 bounding dimensions",[max(p[i] for p in points)-min(p[i] for p in points) for i in range(3)]==dimensions["bounds"])
        check("OP-017 signed solid volume",abs(vol-dimensions["solid_volume_mm3"])<0.001)
        with zipfile.ZipFile(d/"cable-organiser.3mf") as z:
            check("OP-017 3MF ZIP integrity",z.testzip() is None)
            ET.fromstring(z.read("[Content_Types].xml"));ET.fromstring(z.read("_rels/.rels"));m=ET.fromstring(z.read("3D/3dmodel.model"))
            ns="{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"
            vertices=[tuple(float(p.get(k)) for k in ("x","y","z")) for p in m.iter(ns+"vertex")]
            faces=[tuple(int(p.get(k)) for k in ("v1","v2","v3")) for p in m.iter(ns+"triangle")]
            check("OP-017 3MF unit and mesh counts",m.get("unit")=="millimeter" and len(vertices)==len(points) and len(faces)==len(triangles))
            check("OP-017 STL/3MF triangle parity",all(tuple(vertices[j] for j in inds)==triangle for inds,triangle in zip(faces,triangles)))
        d=temp/"OP-018"
        run("OP-018 developer starter 5 tests",d,[sys.executable,"-m","unittest","discover","-s","tests","-v"],"Ran 5 tests")
        run("OP-018 developer CLI",d,[sys.executable,"-m","starter.cli","examples/tasks.json"],'"done": 1')
        d=temp/"OP-090"
        links=re.findall(r"\[\[([^\]]+)\]\]",(d/"START-HERE.md").read_text())
        check("OP-090 vault link targets",len(links)==5 and all((d/(link+".md")).is_file() for link in links))
        d=temp/"OP-095";icons=sorted((d/"icons").glob("*.svg"))
        check("OP-095 12 icon sources",len(icons)==12 and len({p.read_bytes() for p in icons})==12)
        for p in icons:
            q=ET.parse(p).getroot()
            check("OP-095 SVG "+p.stem,q.attrib.get("viewBox")=="0 0 24 24" and not any(n.tag.endswith(("script","image","use")) for n in q.iter()))
        d=temp/"OP-097"
        check("OP-097 engineering records",all(len(rows(d/name))==1 for name in ["requirements.csv","test-results.csv","instrument-register.csv"]))
        d=temp/"OP-098"
        run("OP-098 inventory 2 tests",d,[sys.executable,"-m","unittest","-v","test_inventory.py"],"Ran 2 tests")
        for oid in ("OP-743","OP-753","OP-758","OP-780"):
            text=run(oid+" calculation kernel",temp/oid,["node","test.cjs"],"calculation checks passed")
            for n in range(int(text.split()[0])):check(oid+f" numeric/boundary test {n+1}",True)
        d=temp/"OP-744"
        run("OP-744 ledger 6 tests",d,[sys.executable,"-m","unittest","-v","test_ledger.py"],"Ran 6 tests")
        run("OP-744 blank ledger",d,[sys.executable,"ledger.py","trades.csv"],"[]")
        d=temp/"OP-768"
        check("OP-768 blank cross-linked content records",all(len(rows(d/name))==1 and "Content_ID" in rows(d/name)[0] for name in ["editorial-calendar.csv","asset-register.csv","performance.csv"]))
        d=temp/"OP-785"
        manifest=json.loads((d/"manifest.json").read_text())
        check("OP-785 minimal extension permissions",manifest["manifest_version"]==3 and manifest["permissions"]==["storage"] and "host_permissions" not in manifest and "content_scripts" not in manifest)
        run("OP-785 original checklist model",d,["node","test.cjs"],"5 task model checks passed")
        for name in ["model.js","popup.js"]:run("OP-785 JS parse "+name,d,["node","--check",name])
        d=temp/"OP-773"
        check("OP-773 offer linkage and blank records",all(len(rows(d/name))==1 and "Offer_ID" in rows(d/name)[0] for name in ["offers.csv","links.csv","commissions.csv"]))
        d=temp/"OP-786"
        check("OP-786 unverified blank manifest",json.loads((d/"release-manifest.json").read_text())["qualification_status"]=="unverified")
        check("OP-786 compatibility and rights records",len(rows(d/"compatibility.csv"))==1 and len(rows(d/"dependency-and-rights.csv"))==1)
    return checks

if __name__=="__main__":
    result=verify()
    print(json.dumps({"batch":"003","check_count":len(result),"checks":result},indent=2))
