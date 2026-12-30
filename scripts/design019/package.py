"""Assemble exact native-checked prototype packages; all artifacts are original."""
import hashlib,json,subprocess,sys,zipfile,platform
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/"scripts/design019";WORK=ROOT/"work/019"
DEFINITIONS={
"OP-275":("tiles","FieldTile_Laser_Profile_Choices","Three original flat decorative cut profiles: Window Grid, Hex Grid and Ribbon Slots, with closed DXF/SVG paths and PNG previews.","Choose a profile, check dimensions.json, then open the matching DXF in millimetres or editable SVG. Cut-path files have no filled areas. Confirm physical material, kerf and machine settings separately.","Native DXF re-import, closed polylines, conservative inter-cut spacing and CAD extrusion area checks passed. No actual cutting, material, kerf or structural qualification.","Compare the three nominal 100–140 mm profile widths and inspect every closed path before choosing a sample."),
"OP-287":("game","FieldHUD_Original_Game_UI_Kit","Three coordinated UI themes: Moss, Ember and Tidal. 36 transparent PNGs and 36 editable SVGs: panels, button states, inventory slots, bars and four icons. Includes an original Godot demo.","Open contact-sheet.png; choose a theme. Import individual PNGs into your engine or edit the SVGs. Open demo/project.godot in Godot 4.8 for the sample scene.","Godot native imports of all 36 textures and three live scene button signals tested headlessly. No physical device, game-engine-wide, accessibility or rendered player qualification.","The demo has three buttons with distinct normal, hover and pressed textures; the test exercises one signal per theme."),
"OP-299":("material","FieldMeasure_Surface_Material_Estimator","Local-first full-stack rectangular area and whole-pack estimator with editable quantity groups, waste allowance, CSV export and SQLite archive.","Open standalone.html in a modern browser, or run python server.py --port 8768 in the extracted folder using Python 3.10+ and open http://127.0.0.1:8768. Stop with Ctrl+C. Browser file storage may depend on browser settings.","Actual Python/JS exact arithmetic parity and local HTTP SQLite create/list/restart/delete tested on Linux. Area-only approximation, not a cutting layout, structural design or procurement order. Physical device and remote hosting not qualified.","The synthetic 4 m × 3 m room with 10% waste and 2 m² per pack produces 13.2 m² required and 7 whole packs."),
"OP-443":("plugin","FieldContour_LV2_Saturation_Effect","Original stereo LV2 saturation effect, compiled Linux x86-64 bundle, portable C source and three manual drive/mix/level settings.","Extract the bundle and follow your Linux LV2 host's plugin-path instructions. Select FieldContour (urn:fieldlab:contour:1), keep monitoring level low and adjust Drive, Wet mix and Output level. Use build.py output-dir to rebuild on Linux.","Exact Linux x86-64 binary loaded through the LV2 descriptor and native FFmpeg LV2 host; measured stereo output against the original formula. No other host, Windows/macOS binary, mobile or hearing-safety qualification. No musical samples bundled.","Start with the Gentle setting from settings.json; the dry mix at level 1 preserves finite input samples, and level 0 mutes output."),
}
def sha(b):return hashlib.sha256(b).hexdigest()
def version(cmd):return subprocess.check_output(cmd,text=True,stderr=subprocess.STDOUT).splitlines()[0]
def package():
    native={}
    native["OP-275"]=json.loads((WORK/"tiles/dimensions.json").read_text())
    assert len(native["OP-275"])==3 and all(x["native_dxf_import"] for x in native["OP-275"].values())
    for f in (WORK/"tiles").glob("*.svg"):ET.parse(f)
    native["OP-287"]={"texture_count":36,"button_signal_count":3,"log":(WORK/"game-test.log").read_text().strip()}
    assert "FIELDHUD_NATIVE textures=36 buttons=3 pressed_signals=3" in native["OP-287"]["log"]
    game=json.loads((WORK/"game/assets.json").read_text());assert sum(len(x) for x in game.values())==36
    for skin,parts in game.items():
        for item,m in parts.items():
            ET.parse(WORK/"game"/m["editable_svg"])
            with Image.open(WORK/"game"/m["png"]) as im:im.load();assert list(im.size)==m["pixels"]
    result=subprocess.run([sys.executable,str(SRC/"material/test_material.py"),"-v"],capture_output=True,text=True,check=True,timeout=60)
    assert "Ran 4 tests" in result.stderr and "OK" in result.stderr and "skipped" not in result.stderr
    native["OP-299"]={"log":result.stderr.strip(),"http_sqlite":True,"python_js_parity":True}
    native["OP-443"]=json.loads(subprocess.check_output([sys.executable,str(SRC/"plugin/test_plugin.py"),str(WORK/"plugin/FieldContour.lv2")],text=True,timeout=60))
    files={}
    for oid,(folder,name,desc,first,limit,check) in DEFINITIONS.items():
        dest=ROOT/"products"/oid/(oid+"_"+name+".zip");dest.parent.mkdir(parents=True,exist_ok=True)
        entries={"README.md":f"# {name.replace('_',' ')}\n\n{desc}\n\n## First use\n\n{first}\n\n{check}\n\n## Evidence and boundaries\n\n{limit}\n\nOriginal AI-assisted work; MIT licence included. No customer or commercial acceptance.\n".encode(),"LICENSE.txt":(ROOT/"LICENSE").read_bytes().replace(b"\r\n",b"\n")}
        def add_tree(base,prefix=""):
            for p in sorted(base.rglob("*")):
                rel=p.relative_to(base)
                if p.is_file() and not any(x in (".godot","__pycache__") for x in rel.parts) and p.suffix not in (".import",".uid",".pyc"):
                    entries[prefix+rel.as_posix()]=p.read_bytes()
        if folder=="tiles":
            add_tree(WORK/folder);entries["generate.py"]=(SRC/"tiles.py").read_bytes()
        elif folder=="game":
            add_tree(WORK/folder);entries["generate.py"]=(SRC/"game/make.py").read_bytes()
        elif folder=="material":
            add_tree(SRC/folder)
            html=entries["index.html"].decode().replace('<link rel="stylesheet" href="styles.css">','<style>'+entries["styles.css"].decode()+'</style>').replace('<script defer src="app.js"></script>','').replace("</body>",'<script>'+entries["app.js"].decode()+'</script></body>')
            entries["standalone.html"]=html.encode()
        elif folder=="plugin":
            add_tree(SRC/folder,"source/");add_tree(WORK/folder)
        entries["asset-manifest.json"]=(json.dumps({"opportunity":oid,"version":"0.1.0","origin":"original AI-assisted work; no external creative assets bundled","members":{k:{"sha256":sha(v),"bytes":len(v)} for k,v in entries.items()}},indent=2)+"\n").encode()
        with zipfile.ZipFile(dest,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
            for n,b in sorted(entries.items()):
                zi=zipfile.ZipInfo(n,(2026,12,30,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=0o100644<<16;z.writestr(zi,b)
        with zipfile.ZipFile(dest) as z:assert z.testzip() is None and set(z.namelist())==set(entries)
        files[dest.relative_to(ROOT).as_posix()]={"sha256":sha(dest.read_bytes()),"bytes":dest.stat().st_size,"member_count":len(entries),"zip_integrity":"PASS"}
    meta={"batch":"design019","date":"2026-12-30","stage":"prototype","validation":"Native DXF/CadQuery, Godot textures and signals, local HTTP/SQLite and LV2 host processing; no independent or commercial acceptance.","files":files}
    import cadquery,ezdxf
    proof={"batch":"design019","date":"2026-12-30","environment":{"platform":platform.system()+" "+platform.machine(),"Python":sys.version.split()[0],"CadQuery":cadquery.__version__,"ezdxf":ezdxf.__version__,"Godot":version(["godot","--version"]),"Inkscape":version(["inkscape","--version"]),"FFmpeg":version(["ffmpeg","-version"]),"compiler":version(["cc","--version"]),"Node":version(["node","--version"])},"scope":"Actual local native tests. No fabrication, physical device, independent or commercial acceptance.","checks":native,"artifacts":files}
    for suffix,d in (("manifest",meta),("native-tests",proof)):(ROOT/"products/evidence"/f"batch-design019-{suffix}.json").write_text(json.dumps(d,indent=2)+"\n")
    print(json.dumps(files,indent=2))
if __name__=="__main__":package()
