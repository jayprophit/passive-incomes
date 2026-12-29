"""Package verified original output files, preserve exact bytes, and record native checks."""
from __future__ import annotations
import csv, hashlib, json, math, struct, subprocess, wave, zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/"work"
DEFINITIONS={
"OP-100":("game","Field_Station_Game_Props","Four original low-poly environmental props for an independent research-habitat theme.","Use GLB in a compatible 3D/game editor or OBJ with its adjacent MTL. Open field-station.blend for the editable showroom; generate.py recreates the models in Blender.","Native Blender GLB/OBJ re-imports and Godot 4.8 GLB scene imports passed; other engines, devices and production use not yet qualified.","game.py"),
"OP-244":("cad","FieldGrid_Modular_Trays","Three matched-footprint, non-load-bearing desktop organisation trays.","Choose square (40×40), double (80×40) or large (80×80) tray; review dimensions.json and drawing, then open STEP or import STL into a compatible slicer. Modify generate.py in CadQuery.","Native STEP solid, bounding box and volume checks plus closed STL edge checks. No physical printing or fit testing; do not use for food, load-bearing, electrical or safety-critical purposes.","cad.py"),
"OP-272":("art","FieldNotes_Science_Illustrations","Three original conceptual physics diagrams, each with light and dark variations.","Open SVG in an editor or use the corresponding 1600×1000 PNG. Reflection angles are measured from the normal; vector addition uses head-to-tail construction; the waveform shows wavelength and amplitude.","Native Inkscape renders and PNG decode; visual inspection. Conceptual diagrams, not photographs or accredited instructional content.","illustrations.py"),
"OP-448":("motion","FieldMotion_Silent_Backgrounds","Two original silent motion backgrounds, with an intentionally clear left title area.","Use MP4 or WebM on a compatible editor; use generate.py with the motion subcommand and edit its THEMES definition to change colours. The JSON records the rendered palette.","Native FFmpeg full decode, dimensions, frame count, silence and frame-difference tests. Specific editor compatibility and continuous looping behaviour remain unverified.","media.py"),
"OP-438":("sfx","FieldSignal_UI_Sound_Library","Eight original non-musical synthetic interface and mechanical one-shot sound effects.","Audition WAV masters or lossless FLAC in a compatible player. Import individual samples into your own project; sounds.json lists sample rate, duration and peak. Regenerate with generate.py sfx.","Native FLAC decode matches WAV PCM; verify peak, non-silence, sample length, unique waveforms. No existing recordings, music, recognisable melodies, sampled voices or host-plugin claims.","media.py"),
"OP-453":("plugin","Field_Scene_Inventory_Godot","Read-only Godot editor scene-inventory plugin with a runnable synthetic scene.","Open project.godot in Godot 4; select the example scene, enable Field Scene Inventory if necessary, and click Inspect edited scene in its dock. To integrate, copy addons/field_inventory into your project and enable it under Project Settings > Plugins.","Native Godot 4.8 headless core test and editor activation passed. GUI button interaction, other Godot versions, Unity, Unreal and device compatibility not verified. Counts vertex entries per mesh instance, not draw calls, GPU memory or rendered triangles.",None),
}
def sha(data):return hashlib.sha256(data).hexdigest()
def call(args):return subprocess.run(args,check=True,capture_output=True).stdout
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
    cad=json.loads((WORK/"cad/dimensions.json").read_text());checks["OP-244"]={}
    for key,record in cad.items():
        assert record["step_import_valid"]
        ET.parse(WORK/"cad"/f"{key}-drawing.svg")
        checks["OP-244"][key]={**record,**stl_check(WORK/"cad"/f"{key}.stl",record["size_mm"])}
    log=(WORK/"game.log").read_text()
    game=json.loads((WORK/"game/models.json").read_text());checks["OP-100"]={}
    for key,record in game.items():
        for ext in ("glb","obj"):assert f"PASS native import {key} {ext}" in log
        glb=(WORK/"game"/f"{key}.glb").read_bytes();assert struct.unpack_from("<4sII",glb)==(b"glTF",2,len(glb))
        assert (WORK/"game"/f"{key}.mtl").is_file()
        assert f"FIELD_PROP_IMPORT {key} meshes=" in (WORK/"godot-glb-check.log").read_text()
        checks["OP-100"][key]={**record,"blender_glb_reimport":True,"blender_obj_reimport":True,"godot_glb_scene_instantiation":True}
    checks["OP-272"]={}
    for p in sorted((WORK/"art").glob("*.svg")):
        ET.parse(p)
        with Image.open(p.with_suffix(".png")) as im:
            im.load();assert im.size==(1600,1000) and len(im.getcolors(1000000))>50
        checks["OP-272"][p.stem]={"svg_parse":True,"png_decode":True,"dimensions":[1600,1000]}
    checks["OP-448"]={}
    for p in sorted((WORK/"motion").glob("*")):
        if p.suffix not in (".mp4",".webm"):continue
        info=json.loads(call(["ffprobe","-v","error","-count_frames","-show_streams","-of","json",str(p)]))
        assert len(info["streams"])==1
        video=info["streams"][0];assert video["codec_type"]=="video" and (video["width"],video["height"])==(960,540) and video["nb_read_frames"]=="96" and video["r_frame_rate"]=="24/1"
        hashes=call(["ffmpeg","-nostdin","-v","error","-i",str(p),"-f","framemd5","-"]).decode().splitlines()
        frames=[l.split(",")[-1].strip() for l in hashes if l and not l.startswith("#")]
        assert len(frames)==96 and len(set(frames))>10
        checks["OP-448"][p.name]={"codec":video["codec_name"],"decoded_frames":len(frames),"distinct_frames":len(set(frames)),"width":960,"height":540,"fps":24,"audio_streams":0}
    checks["OP-438"]={}
    unique=set()
    for item in json.loads((WORK/"sfx/sounds.json").read_text()):
        p=WORK/"sfx"/(item["id"]+".wav")
        with wave.open(str(p),"rb") as w:
            assert (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes())==(1,2,48000,item["duration_samples"])
            pcm=w.readframes(w.getnframes());values=struct.unpack("<"+"h"*(len(pcm)//2),pcm)
        assert max(map(abs,values))==24000 and values[0]==0 and abs(values[-1])<100
        assert sha(pcm) not in unique;unique.add(sha(pcm))
        decoded=call(["ffmpeg","-nostdin","-v","error","-i",str(p.with_suffix(".flac")),"-f","s16le","-acodec","pcm_s16le","-"])
        assert decoded==pcm
        checks["OP-438"][item["id"]]={**item,"flac_matches_pcm":True,"pcm_sha256":sha(pcm)}
    core=(WORK/"plugin-core-v2.log").read_text();editor=(WORK/"plugin-editor-v2.log").read_text()
    assert "FIELD_INVENTORY_CORE" in core and " PASS" in core and "SCRIPT ERROR" not in core
    assert "FIELD_INVENTORY_EDITOR_READY" in editor and "SCRIPT ERROR" not in editor and "ERROR:" not in editor
    checks["OP-453"]={"headless_core":"PASS","editor_activation":"PASS","fixture_counters":{"nodes":4,"mesh_instances":2,"surfaces":2,"vertices":48},"initial_failure":"GDScript type inference for arrays; corrected by explicit Array type"}
    return checks
def pack():
    checks=native_verify();files={}
    for oid,(folder,name,desc,first,limit,source) in DEFINITIONS.items():
        p=ROOT/"products"/oid/(oid+"_"+name+".zip");p.parent.mkdir(parents=True,exist_ok=True)
        readme=f"# {name.replace('_',' ')}\n\n{desc}\n\n## First use\n\n{first}\n\n## Evidence and limitations\n\n{limit}\n\nOriginal AI-assisted designs; no external creative assets included. Public repository MIT licence is embedded. No customer or commercial validation.\n"
        entries={"README.md":readme.encode(),"LICENSE.txt":(ROOT/"LICENSE").read_bytes()}
        for q in sorted((WORK/folder).rglob("*")):
            rel=q.relative_to(WORK/folder)
            if q.is_file() and not any(x.startswith(".") for x in rel.parts) and q.suffix not in (".uid",".tmp",".blend1"):
                entries[rel.as_posix()]=q.read_bytes()
        if source:entries["generate.py"]=(ROOT/"scripts/creative_batch012"/source).read_bytes()
        if oid=="OP-100":
            entries["preview_scene.py"]=(ROOT/"scripts/creative_batch012/preview_scene.py").read_bytes()
        entries["asset-manifest.json"]=(json.dumps({"opportunity":oid,"version":"0.1.0","origin":"original AI-assisted standalone assets; no third-party asset data","members":{k:{"sha256":sha(v),"bytes":len(v)} for k,v in entries.items()}},indent=2)+"\n").encode()
        with zipfile.ZipFile(p,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
            for n,b in sorted(entries.items()):
                info=zipfile.ZipInfo(n,(2026,12,29,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;z.writestr(info,b)
        with zipfile.ZipFile(p) as z:assert z.testzip() is None and set(z.namelist())==set(entries)
        rel=p.relative_to(ROOT).as_posix();files[rel]={"sha256":sha(p.read_bytes()),"bytes":p.stat().st_size,"member_count":len(entries),"zip_integrity":"PASS"}
    out=ROOT/"products/evidence";manifest={"batch":"creative012","date":"2026-12-29","stage":"prototype","validation":"Native tools and local synthetic fixtures; no physical manufacture, full device compatibility, customer, independent or commercial acceptance.","files":files}
    (out/"batch-creative012-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    proof={"batch":"creative012","date":"2026-12-29","environment":{"platform":"Linux x86_64 workspace","CadQuery":"2.7.0","Blender":"4.3.2","Godot":"4.8.stable.official.6b1d9928d","FFmpeg":"7.1.6","Inkscape":call(["inkscape","--version"]).decode().strip()},"scope":"Actual native export/import, decode, geometry and synthetic plugin checks; no independent review.","checks":checks,"artifacts":files}
    (out/"batch-creative012-native-tests.json").write_text(json.dumps(proof,indent=2)+"\n")
    print(json.dumps({k:{"bytes":v["bytes"],"members":v["member_count"]} for k,v in files.items()},indent=2))
if __name__=="__main__":pack()
