"""Package exact original artifacts and native qualification outputs."""
from __future__ import annotations
import hashlib,json,math,struct,zipfile,sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/"work/017"
DEFINITIONS={
"OP-248":("robotics","FieldMotion_Robotics_Component_Choices","Two unpowered robotics mounting-plate concepts with separate L-brackets; compact and extended sizes.","Review dimensions.json and footprint drawings; open STEP for solid geometry or import STL into compatible software. Regenerate with python generate.py robotics output.","Native STEP re-import, nominal dimensions, hole-volume checks and closed STL edge checks. No physical print, fit, motor mounting, load, vibration or electrical qualification.","cad.py"),
"OP-249":("nursery","FieldGrow_Nursery_Tray_Choices","Two original nested plant nursery tray concepts with drain apertures and an open collection reservoir.","Review dimensions.json, choose desk or window size and inspect the STEP and STL geometry. Regenerate with python generate.py nursery output.","Native STEP re-import, drain-hole volume and nominal clearance checks, no CAD overlap and closed STL edge checks. No physical watertightness, plant-growth, food-contact or material suitability testing.","cad.py"),
"OP-285":("characters","FieldKin_Articulated_Robot_Characters","Two original stylised rigid robot characters, Moss Scout and Dune Courier, with one synchronized scan clip per GLB.","Open the editable Blender files or import the GLBs. Inspect the PNG previews and characters.json. The Scan clip animates the head and both shoulders.","Native Blender GLB re-import and Godot 4.8 scene import/playback passed, including observed motion on three pivots. Rigid articulated hierarchy, not skinned or humanoid-retargeted; other engines and devices untested.","characters.py"),
}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def stl(path,dims):
    raw=path.read_bytes();n=struct.unpack_from("<I",raw,80)[0];assert len(raw)==84+50*n and n>0
    edges=Counter();verts=[]
    for i in range(n):
        d=struct.unpack_from("<12fH",raw,84+50*i)
        v=[tuple(round(x,5) for x in d[j:j+3]) for j in (3,6,9)]
        assert len(set(v))==3 and all(math.isfinite(x) for t in v for x in t)
        verts.extend(v)
        for a,b in zip(v,v[1:]+v[:1]):edges[tuple(sorted((a,b)))]+=1
    bounds=[max(v[k] for v in verts)-min(v[k] for v in verts) for k in range(3)]
    assert set(edges.values())=={2},(path,Counter(edges.values()))
    assert all(abs(a-b)<.02 for a,b in zip(bounds,dims))
    return {"triangles":n,"closed_edge_incidence":True,"bounds_mm":bounds}

def verify():
    checks={}
    for oid,kind in [("OP-248","robotics"),("OP-249","nursery")]:
        checks[oid]={}
        for name,info in json.loads((WORK/kind/"dimensions.json").read_text()).items():
            ET.parse(WORK/kind/(name+"-drawing.svg"))
            for label,rec in info["parts"].items():
                assert rec["native_step_reimport"] and rec["volume_mm3"]>0
                rec.update(stl(WORK/kind/(name+"-"+label+".stl"),rec["bounds_mm"]))
            checks[oid][name]=info
    checks["OP-285"]={}
    gd=(WORK/"godot-check.log").read_text();blender=(WORK/"characters.log").read_text()
    for name,record in json.loads((WORK/"characters/characters.json").read_text()).items():
        raw=(WORK/"characters"/(name+".glb")).read_bytes();assert struct.unpack_from("<4sII",raw)==(b"glTF",2,len(raw))
        n=struct.unpack_from("<I",raw,12)[0];doc=json.loads(raw[20:20+n]);clip,=doc["animations"]
        assert clip["name"]=="Scan" and len(clip["channels"])>=3
        assert f"CHARACTER_GODOT {name} meshes=21 clip=Scan" in gd
        assert f"CHARACTER_NATIVE {name.replace('-',' ').title()} 21 3" in blender
        with Image.open(WORK/"characters"/(name+"-preview.png")) as im:
            im.load();assert im.size==(480,480)
        checks["OP-285"][name]={**record,"preview_size":[480,480],"native_godot_playback_and_three_pivots":True}
    return checks
def pack():
    checks=verify();files={}
    for oid,(folder,name,desc,first,limit,source) in DEFINITIONS.items():
        p=ROOT/"products"/oid/(oid+"_"+name+".zip");p.parent.mkdir(parents=True,exist_ok=True)
        entries={"README.md":f"# {name.replace('_',' ')}\n\n{desc}\n\n## First use\n\n{first}\n\n## Evidence and limitations\n\n{limit}\n\nOriginal AI-assisted design. Public repository MIT licence is embedded. No customer or commercial validation.\n".encode(),"LICENSE.txt":(ROOT/"LICENSE").read_bytes()}
        for q in sorted((WORK/folder).iterdir()):
            if q.is_file() and q.suffix not in (".blend1",".tmp"):entries[q.name]=q.read_bytes()
        entries["generate.py"]=(ROOT/"scripts/design017"/source).read_bytes()
        if oid=="OP-285":
            for n in ("preview.py","check_characters.gd"):entries[n]=(ROOT/"scripts/design017"/n).read_bytes()
        entries["asset-manifest.json"]=(json.dumps({"opportunity":oid,"version":"0.1.0","origin":"original AI-assisted standalone designs; no external creative asset data","members":{k:{"sha256":sha(v),"bytes":len(v)} for k,v in entries.items()}},indent=2)+"\n").encode()
        with zipfile.ZipFile(p,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
            for n,b in sorted(entries.items()):
                zi=zipfile.ZipInfo(n,(2026,12,29,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=0o100644<<16;z.writestr(zi,b)
        with zipfile.ZipFile(p) as z:assert z.testzip() is None and set(z.namelist())==set(entries)
        files[p.relative_to(ROOT).as_posix()]={"sha256":sha(p.read_bytes()),"bytes":p.stat().st_size,"member_count":len(entries),"zip_integrity":"PASS"}
    dest=ROOT/"products/evidence"
    manifest={"batch":"design017","date":"2026-12-29","stage":"prototype","validation":"Native CAD and Blender/Godot checks; not physical fabrication, independent or commercial acceptance.","files":files}
    proof={"batch":"design017","date":"2026-12-29","environment":{"platform":"Linux x86_64 workspace","CadQuery":"2.7.0","Blender":"4.3.2","Godot":"4.8.stable.official.6b1d9928d"},"scope":"Eight native CAD solids re-imported; closed STL meshes; two articulated characters, three pivots tested per clip. No physical or independent review.","checks":checks,"artifacts":files}
    for name,data in [("manifest",manifest),("native-tests",proof)]:
        (dest/f"batch-design017-{name}.json").write_text(json.dumps(data,indent=2)+"\n")
    print(json.dumps(files,indent=2))
if __name__=="__main__":pack()
