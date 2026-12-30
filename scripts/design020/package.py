"""Assemble Signal Harbour from fresh, checked native exports."""
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET
import hashlib
import json
import platform
import struct
import subprocess
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/"scripts/design020"
WORK=ROOT/"work/020"
DEFINITIONS={
    "OP-447":("fx","Signal_Harbour_Transitions",
        "Three moving masks for a cut between two shots. Choose a wave, a circular aperture or sliding dock shutters. Each has a landscape and a portrait version.",
        "Extract the folder and open index.html. Place two clips on overlapping tracks. Use a wide or vertical MP4 as a luminance mask on the incoming clip. Black keeps the outgoing shot visible. White reveals the incoming shot.",
        "These silent MP4 files carry brightness masks. They need an editor with a luma matte control. Editor-specific installation and playback on phones remain untested.",
        "At 24 fps, overlap the clips by 30 frames. The first frame should show only the outgoing clip and the last only the incoming clip. Invert the mask if your editor reverses them."),
    "OP-455":("boards","The_Last_Crossing_Storyboard",
        "Six editable illustrations follow a fishing boat into harbour at dusk. Includes PNGs, a printable shot board, a blank planning sheet and a timed shot list.",
        "Start with Sheet.jpg or open index.html. Use blank.html for a new sequence. Edit the SVG panels in a vector editor or import crossing.json into Cue Desk to change timings.",
        "This is a storyboard and timing example. Camera instructions describe a proposed shoot. Physical print layout and field use need a crew trial.",
        "Read the six panels in order, then compare the cues and frame counts with crossing.json. The last panel starts at 14 seconds and 12 frames at 24 fps."),
    "OP-456":("desk","Cue_Desk",
        "Plan shots, change their order, mark takes as filmed and export a timed CSV or a reusable JSON project. Save separate versions in browser storage or a local SQLite database.",
        "Extract the ZIP and open standalone.html in a browser. For a persistent desktop archive, run python server.py with Python 3.10 or later in the extracted folder, then open http://127.0.0.1:8769. Stop the server with Ctrl+C.",
        "Single-user local archive with up to 100 versions. Storage for local HTML files depends on the browser. Export JSON before switching device or clearing storage. Use only on a trusted computer.",
        "The example has six shots and runs for 19 seconds at 24 fps. Add 24 frames to any shot and check for 20 seconds. A change in frame rate preserves frame counts."),
    "OP-458":("models","Signal_Harbour_Props",
        "A breakwater light, channel marker, twin mooring posts and line reel. Each model has a coloured GLB, a single-solid STEP file and a binary STL mesh.",
        "Start with Harbour-models.jpg. Choose GLB to keep the colours or STEP to edit a solid. Import STL in millimetres. Compare the bounding box with dimensions.json before rescaling.",
        "These are decorative miniature props. Fabrication, physical strength, game performance and engine-specific materials remain untested. Never use them as working navigation or mooring equipment.",
        "Open the breakwater light in a 3D viewer. It should be about 85.5 mm tall, or 0.0855 m in a metre-based scene. Keep the GLB root scale intact."),
    "OP-467":("sounds","Signal_Harbour_One_Shots",
        "Twelve original, synthesised sound effects. Each latch, winch, rope and wave has three takes. Includes mono 48 kHz 16-bit WAV files and a Python generator.",
        "Extract the ZIP and open index.html. Start at low volume and compare three takes in a group. Drag a WAV into your audio editor or run python source/foley.py new-bank --seed 2719 in the extracted folder.",
        "The sounds are synthetic effects. Check playback levels and timing in your own editor. Hardware, sample-library plug-ins and listening tests with buyers remain unverified.",
        "Place latch-02 under the second panel of The last crossing, then compare it with latch-01. All six example cue names match supplied WAV files.")
}
SOURCES={"fx":["mattes.py"],"boards":["boards.py"],"models":["props.py","scale_glb.py","preview.py"],"sounds":["foley.py"]}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def dump(doc):
    return (json.dumps(doc,indent=2,ensure_ascii=False)+"\n").encode()


def mesh(data):
    faces=struct.unpack_from("<I",data,80)[0]
    assert faces and len(data)==84+50*faces
    edges=Counter()
    for i in range(faces):
        p=[tuple(round(c,5) for c in struct.unpack_from("<3f",data,96+50*i+12*j)) for j in range(3)]
        assert len(set(p))==3
        for a,b in zip(p,p[1:]+p[:1]):
            edges[tuple(sorted((a,b)))]+=1
    assert set(edges.values())=={2}
    return {"triangles":faces,"paired_edges":len(edges)}


def preview(entries,folder,title):
    tag,suffix=("video",".mp4") if folder=="fx" else ("audio",".wav")
    cards=[]
    for name in sorted(entries):
        if name.endswith(suffix):
            label=name[:-4].replace("-"," ").capitalize()
            cards.append(f'<article><h2>{label}</h2><{tag} controls preload="metadata" aria-label="{label}" src="{name}"></{tag}><a href="{name}" download>Save {name}</a></article>')
    help_text="Choose a landscape or portrait mask. Black holds the first shot and white reveals the second." if folder=="fx" else "Start at low volume. Compare three takes of each sound, then save the WAV you want."
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>body{{font:16px/1.5 system-ui;background:#f0f4f3;color:#163943;width:min(94%,1120px);margin:32px auto}}
main{{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(100%,310px),1fr))}}
article{{background:white;border-radius:14px;padding:16px;min-width:0}}h2{{font-size:20px;margin:0 0 16px}}audio,video{{width:100%;max-height:360px}}a{{color:#175c58;display:inline-block;padding:12px 0}}</style></head>
<body><h1>{title}</h1><p>{help_text}</p><main>{"".join(cards)}</main></body></html>""".encode()


def collect(folder,title):
    base=SRC/"desk" if folder=="desk" else WORK/folder
    extensions={"desk":{".py",".js",".html",".css"},"models":{".glb",".stl",".step",".json",".jpg"},
                "boards":{".svg",".json",".png",".html",".jpg"},"fx":{".mp4",".json"},"sounds":{".wav",".json"}}
    files={p.name:p.read_bytes() for p in sorted(base.iterdir()) if p.suffix in extensions[folder] and p.is_file()}
    for name in SOURCES.get(folder,[]):
        files["source/"+name]=(SRC/name).read_bytes()
    if folder=="desk":
        body=files["index.html"].decode().replace('<link rel="stylesheet" href="style.css">','<style>'+files["style.css"].decode()+'</style>')
        body=body.replace('<script defer src="sample.js"></script><script defer src="app.js"></script>','')
        scripts=''.join('<script>'+files[k].decode()+'</script>' for k in ("sample.js","app.js"))
        files["standalone.html"]=body.replace('</body>',scripts+'</body>').encode()
    if folder in ("fx","sounds"):
        files["index.html"]=preview(files,folder,title)
    return files


def native_checks():
    def read(name):
        return json.loads((WORK/name).read_bytes())
    cues=read("boards/crossing.json")
    assert (SRC/"desk/sample.js").read_text(encoding="utf8")=="const SAMPLE = "+(WORK/"boards/crossing.json").read_text().strip()+";\n"
    checks={}
    for i,row in enumerate(cues["shots"],1):
        ET.parse(WORK/f"boards/frame-{i:02}.svg")
        assert (WORK/"sounds"/(row["cue"]+".wav")).is_file()
        subprocess.run(["ffmpeg","-v","error","-xerror","-i",WORK/f"boards/frame-{i:02}.png","-f","null","-"],check=True)
    checks["OP-455"]={"panels":len(cues["shots"]),"frames":sum(x["frames"] for x in cues["shots"]),
                      "fps":cues["fps"],"matched_cues":[s["cue"] for s in cues["shots"]]}
    checks["OP-447"]=read("fx/mattes.json")
    checks["OP-467"]=read("sounds/bank.json")
    models=read("models/dimensions.json")
    for name,record in read("models/blender-import.json").items():
        models[name].update(record,**mesh((WORK/f"models/{name}.stl").read_bytes()))
    checks["OP-458"]=models
    run=subprocess.run([sys.executable,SRC/"desk/test_desk.py","-v"],capture_output=True,text=True,check=True,timeout=60)
    tests=[line.split()[0] for line in run.stderr.splitlines() if line.endswith(" ... ok")]
    assert len(tests)==5 and run.stderr.strip().endswith("OK")
    checks["OP-456"]={"passed":tests}
    return checks


def package():
    import cadquery
    import numpy
    checks=native_checks()
    files={}
    for oid,(folder,name,desc,first,limit,check) in DEFINITIONS.items():
        title=name.replace("_"," ")
        dest=ROOT/"products"/oid/f"{oid}_{name}.zip"
        dest.parent.mkdir(parents=True,exist_ok=True)
        entries=collect(folder,title)
        entries["LICENSE.txt"]=(ROOT/"LICENSE").read_bytes().replace(b"\r\n",b"\n")
        entries["README.md"]=f"# {title}\n\n{desc}\n\n## First use\n\n{first}\n\n{check}\n\n## Boundaries\n\n{limit}\n\nOriginal AI-assisted prototype under the included MIT licence. Independent review and buyer trials are outstanding.\n".encode()
        members={k:{"sha256":sha(v),"bytes":len(v)} for k,v in sorted(entries.items())}
        entries["asset-manifest.json"]=dump({"opportunity":oid,"version":"0.1.0","origin":"Original AI-assisted work. No external creative assets bundled.","members":members})
        with zipfile.ZipFile(dest,"w") as archive:
            for key,data in sorted(entries.items()):
                info=zipfile.ZipInfo(key,(2026,12,30,0,0,0))
                info.external_attr=0o100644<<16
                archive.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=7)
        with zipfile.ZipFile(dest) as archive:
            assert archive.testzip() is None and set(archive.namelist())==set(entries)
        files[dest.relative_to(ROOT).as_posix()]={"sha256":sha(dest.read_bytes()),"bytes":dest.stat().st_size,"member_count":len(entries),"zip_integrity":"PASS"}
    def version(*args):
        return subprocess.check_output(args,text=True).splitlines()[0]
    env={"system":platform.system()+" "+platform.machine(),"Python":platform.python_version(),"Node":version("node","--version"),
         "Inkscape":version("inkscape","--version"),"Blender":version("blender","--version"),"CadQuery":cadquery.__version__,
         "NumPy":numpy.__version__,"FFmpeg":version("ffmpeg","-version")}
    common={"batch":"design020","date":"2026-12-30","stage":"prototype"}
    proof=dict(common,environment=env,scope="Local generation and native checks. No physical device, manufacturing, independent or commercial acceptance.",checks=checks,artifacts=files)
    for key,body in [("native-tests",proof),("manifest",dict(common,files=files))]:
        (ROOT/f"products/evidence/batch-design020-{key}.json").write_bytes(dump(body))
    print(json.dumps(files,indent=2))


if __name__=="__main__":
    package()
