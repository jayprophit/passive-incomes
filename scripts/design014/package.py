"""Package actual original artifacts from the native design work directory."""
from __future__ import annotations
import hashlib,json,math,re,struct,subprocess,sys,zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/"work"
DEFINITIONS={
"OP-245":("enclosure","FieldCase_Enclosure_Choices","Two original removable-lid electronics enclosure concepts, compact and wide.","Review dimensions.json and the SVG drawings, open STEP solids or STL meshes. Recreate with generate.py and CadQuery.","Native STEP re-import and volume/bounds, no nominal assembly overlap and closed STL edge checks. No physical print, fit, heat, ingress or electrical qualification.","enclosure.py"),
"OP-398":("pcb","FieldLab_Passive_Divider_PCB","Original passive low-voltage educational divider board with editable KiCad layout and interchange files.","Open field-lab-divider.kicad_pcb in KiCad; compare schematic.svg, netlist.json and bom.csv; inspect the Gerber and drill exports.","KiCad 10 native DRC reports zero errors, warnings and unconnected items under its configured rules; conceptual SVG schematic, no editable KiCad schematic or schematic parity. Not fabricated or powered; educational only.","pcb.py"),
"OP-286":("environment","Rain_Court_Modular_Environment","Six original low-poly environmental modules and a complete research-garden scene.","Open rain-court.blend or import individual GLB modules. Use rain-court-preview.png as a visual reference and modules.json for module metadata.","Native Blender and Godot 4.8 GLB scene imports passed for seven files; other engines, collision, materials, navigation and device performance unverified.","environment.py"),
"OP-459":("texture","Field_Surface_PBR_Choices","Three original procedurally tileable surface choices: kiln ochre, river slate and brushed copper.","Use materials.json and map suffixes to assign base colour, roughness, normal and metalness to each material. Normals use OpenGL +Y.","Twelve PNG maps decoded, dimensions and procedural periodicity checked. Not measured photogrammetry; renderer/material appearance and target-device performance unverified.","textures.py"),
"OP-471":("waveform","Waveform_Workbench","Responsive local-first WAV analysis app with real HTTP API, PCM16 analysis, SQLite reports and CSV export.","Run python3 server.py (Windows: py -3 server.py) and open http://127.0.0.1:8080. Upload an eligible WAV and inspect or export the report. Run python3 test_server.py to verify.","Eight synthetic real HTTP tests exercise measurement, persistence, duplicate prevention, CSV, deletion and input/loopback/origin validation; no raw audio kept in database. Single local user; browser, remote deployment and other OS/device qualification outstanding.",None),
}
def sha(b):return hashlib.sha256(b).hexdigest()
def stl_check(path,dims):
    raw=path.read_bytes();n=struct.unpack_from("<I",raw,80)[0];assert len(raw)==84+50*n and n>0
    edges=Counter();vertices=[]
    for i in range(n):
        d=struct.unpack_from("<12fH",raw,84+i*50);v=[tuple(round(x,5) for x in d[j:j+3]) for j in (3,6,9)]
        assert len(set(v))==3 and all(math.isfinite(x) for t in v for x in t)
        vertices.extend(v)
        for a,b in zip(v,v[1:]+v[:1]):edges[tuple(sorted((a,b)))]+=1
    bounds=[max(v[k] for v in vertices)-min(v[k] for v in vertices) for k in range(3)]
    assert all(abs(a-b)<.02 for a,b in zip(bounds,dims)),(path,bounds,dims)
    assert set(edges.values())=={2},(path,Counter(edges.values()))
    return {"triangles":n,"bounds_mm":bounds,"closed_edge_incidence":True}
def native_verify():
    checks={}
    cad=json.loads((WORK/"enclosure/dimensions.json").read_text());checks["OP-245"]={}
    for key,record in cad.items():
        assert record["cad_overlap_mm3"]==0 and record["nominal_clearance_per_side_mm"]==.5
        ET.parse(WORK/"enclosure"/f"{key}-drawing.svg")
        checks["OP-245"][key]={"drawing_svg_valid":True,"nominal_overlap_mm3":0,"parts":{}}
        for name,p in record["parts"].items():
            assert p["solid_volume_mm3"]>0
            checks["OP-245"][key]["parts"][name]={**p,**stl_check(WORK/"enclosure"/f"{key}-{name}.stl",p["bounds_mm"]),"step_reimport_valid":True}
    pcb=json.loads((WORK/"pcb/qualification.json").read_text())
    assert pcb["drc_errors"]==pcb["drc_warnings"]==pcb["unconnected_items"]==0
    report=json.loads((WORK/"pcb/drc.json").read_text())
    assert not report["violations"] and not report["unconnected_items"]
    ET.parse(WORK/"pcb/schematic.svg")
    exports=[x.name for x in sorted((WORK/"pcb/export").iterdir())]
    assert len(exports)==9 and sum(x.endswith(".drl") for x in exports)==2
    checks["OP-398"]={**pcb,"export_files":exports,"native_drc_report":True}
    checks["OP-286"]={}
    log=(WORK/"environment.log").read_text();godot=(WORK/"godot-env-check.log").read_text()
    for key,rec in json.loads((WORK/"environment/modules.json").read_text()).items():
        assert f"ENVIRONMENT_NATIVE_IMPORT {key} {rec['mesh_parts']}" in log
        assert f"RAIN_COURT_IMPORT {key} meshes={rec['mesh_parts']}" in godot
        raw=(WORK/"environment"/f"{key}.glb").read_bytes()
        assert struct.unpack_from("<4sII",raw)==(b"glTF",2,len(raw))
        checks["OP-286"][key]={**rec,"blender_glb_reimport":True,"godot_glb_instantiation":True}
    with Image.open(WORK/"environment/rain-court-preview.png") as im:
        im.load();checks["OP-286"]["render"]={"dimensions":list(im.size),"png_decode":True}
    checks["OP-459"]={}
    for name,rec in json.loads((WORK/"texture/materials.json").read_text()).items():
        assert rec["periodic_error"]<1e-10
        for suffix in rec["maps"]:
            with Image.open(WORK/"texture"/f"{name}-{suffix}.png") as im:
                im.load();assert im.size==(320,320)
        checks["OP-459"][name]={**rec,"png_decoded":len(rec["maps"])}
    result=subprocess.run([sys.executable,str(ROOT/"scripts/design014/waveform/test_server.py")],capture_output=True,text=True,check=True)
    assert "Ran 8 tests" in result.stderr and result.stderr.strip().endswith("OK")
    checks["OP-471"]={"http_tests":8,"failed":0,"suite":re.findall(r"^(test_\w+) .*? \.\.\. ok$",result.stderr,re.M),"browser":"not yet qualified"}
    return checks
def pack():
    checks=native_verify();files={}
    for oid,(folder,name,desc,first,limit,source) in DEFINITIONS.items():
        p=ROOT/"products"/oid/(oid+"_"+name+".zip");p.parent.mkdir(parents=True,exist_ok=True)
        readme=f"# {name.replace('_',' ')}\n\n{desc}\n\n## First use\n\n{first}\n\n## Evidence and limitations\n\n{limit}\n\nOriginal AI-assisted design or software. Public repository MIT licence is embedded. No customer or commercial validation.\n"
        entries={"README.md":readme.encode(),"LICENSE.txt":(ROOT/"LICENSE").read_bytes()}
        base=ROOT/"scripts/design014/waveform" if folder=="waveform" else WORK/folder
        for q in sorted(base.rglob("*")):
            rel=q.relative_to(base)
            if q.is_file() and not any(x.startswith(".") or x=="__pycache__" for x in rel.parts) and q.suffix not in (".uid",".tmp",".blend1",".kicad_prl",".pyc"):
                entries[rel.as_posix()]=q.read_bytes()
        if source:entries["generate.py"]=(ROOT/"scripts/design014"/source).read_bytes()
        entries["asset-manifest.json"]=(json.dumps({"opportunity":oid,"version":"0.1.0","origin":"original AI-assisted standalone assets/code; no third-party creative asset data","members":{k:{"sha256":sha(v),"bytes":len(v)} for k,v in entries.items()}},indent=2)+"\n").encode()
        with zipfile.ZipFile(p,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
            for n,b in sorted(entries.items()):
                info=zipfile.ZipInfo(n,(2026,12,29,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;z.writestr(info,b)
        with zipfile.ZipFile(p) as z:assert z.testzip() is None and set(z.namelist())==set(entries)
        rel=p.relative_to(ROOT).as_posix();files[rel]={"sha256":sha(p.read_bytes()),"bytes":p.stat().st_size,"member_count":len(entries),"zip_integrity":"PASS"}
    out=ROOT/"products/evidence";manifest={"batch":"design014","date":"2026-12-29","stage":"prototype","validation":"Native tools and local synthetic fixtures; no physical manufacture, full device compatibility, customer, independent or commercial acceptance.","files":files}
    (out/"batch-design014-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    proof={"batch":"design014","date":"2026-12-29","environment":{"platform":"Linux x86_64 workspace","CadQuery":"2.7.0","Blender":"4.3.2","Godot":"4.8.stable.official.6b1d9928d","KiCad":"10.0.8","Python":sys.version.split()[0]},"scope":"Actual native export/import, image decode, geometry, PCB DRC and real HTTP tests; no independent review.","checks":checks,"artifacts":files}
    (out/"batch-design014-native-tests.json").write_text(json.dumps(proof,indent=2)+"\n")
    print(json.dumps({k:{"bytes":v["bytes"],"members":v["member_count"]} for k,v in files.items()},indent=2))
if __name__=="__main__":pack()
