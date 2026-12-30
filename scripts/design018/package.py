"""Package the original offline/browser-server apps and native print artwork."""
import hashlib,json,subprocess,shutil,sys,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/"scripts/design018"
WORK=ROOT/"work/018"
DEFINITIONS={
"OP-126":("energy","FieldEnergy_Scenario_Calculator","Local electrical-demand and solar scenario calculator with editable appliance groups, browser and SQLite modes and CSV export.","Open standalone.html in a modern browser; for the SQLite archive, use Python 3.10+ and run python server.py --port 8766, then visit http://127.0.0.1:8766. Stop with Ctrl+C. Example inputs are fictional.","Local Linux Python and JavaScript calculation parity, actual HTTP archive/restart/delete. The model uses entered assumptions, not measured energy, actual self-consumption or a generation forecast. Actual device-browser interactions and remote hosting remain unqualified.",None),
"OP-259":("posters","FieldPrint_Geometric_Poster_Trio","Three original geometric poster designs: Solar Arc, Tidal Lines and Terrace Grid. Each includes an editable SVG, A4 and A3 PDF, A4 300 dpi PNG and preview.","Choose a design and paper size; print the matching PDF at actual size when the printer supports it. Edit the SVG or inspect the raster previews before printing. Generate via python generate.py output with Inkscape, Poppler and Pillow.","Native PDF dimensions, raster rendering and PNG dimensions checked; previews visually inspected. No physical printer, color proof, photographic-content or buyer qualification.","posters.py"),
"OP-446":("video","FieldCut_Local_Video_Trimmer","Local video application for user-supplied MP4 or WebM imports, start/end trim, native MP4/WebM exports, project archive and deletion.","Install Python 3.10+ plus FFmpeg/FFprobe on PATH (with H.264 and VP9 encoders), run python server.py --port 8767 and open http://127.0.0.1:8767 in a modern browser. Import a file you may edit; select seconds and export format. Stop with Ctrl+C.","Actual Linux HTTP import and trim; silent synthetic 3s video yielded two decoded 1.5s exports. Files limited to 32 MiB, 120 seconds and 1920x1080 equivalent pixel count. Audio handling, other operating systems and real device-browser interactions not qualified; local trusted media only, not an internet service.",None),
}
def sha(b):return hashlib.sha256(b).hexdigest()
def verify():
    checks={}
    for oid,directory,test,expected in [("OP-126","energy","test_energy.py","Ran 4 tests"),("OP-446","video","test_video.py","Ran 1 test")]:
        out=subprocess.run([sys.executable,str(SRC/directory/test),"-v"],capture_output=True,text=True,timeout=180,check=True)
        result=out.stdout+out.stderr
        assert expected in result and "OK" in result and "skipped" not in result
        checks[oid]={"test_results":result.strip(),"execution":"actual loopback HTTP with temporary SQLite database","scope":DEFINITIONS[oid][4]}
    records=json.loads((WORK/"posters/print-qualification.json").read_text())
    for name,r in records.items():
        ET.parse(WORK/"posters"/(name+".svg"))
        for fmt in ("A4","A3"):
            b=(WORK/"posters"/(name+"-"+fmt+".pdf")).read_bytes();assert b.startswith(b"%PDF-")
            assert all(abs(x-y*72/25.4)<1 for x,y in zip(r[fmt]["pdf_points"],r[fmt]["mm"]))
        with Image.open(WORK/"posters"/(name+"-A4-300dpi.png")) as im:im.load();assert im.size==(2480,3508)
        with Image.open(WORK/"posters"/(name+"-preview.png")) as im:im.load();assert im.width>100 and im.height>100
    assert len(records)==3
    checks["OP-259"]=records
    return checks

def pack():
    checks=verify();files={}
    for oid,(folder,name,desc,first,limit,source) in DEFINITIONS.items():
        p=ROOT/"products"/oid/(oid+"_"+name+".zip");p.parent.mkdir(parents=True,exist_ok=True)
        entries={"README.md":f"# {name.replace('_',' ')}\n\n{desc}\n\n## First use\n\n{first}\n\n## Evidence and limitations\n\n{limit}\n\nOriginal AI-assisted work. Public repository MIT licence is embedded. Proposed offers remain unvalidated.\n".encode(),"LICENSE.txt":(ROOT/"LICENSE").read_bytes().replace(b"\r\n",b"\n")}
        base=WORK/folder if source else SRC/folder
        for q in sorted(base.iterdir()):
            if q.is_file():entries[q.name]=q.read_bytes()
        if source:entries["generate.py"]=(SRC/source).read_bytes()
        if folder=="energy":
            html=entries["index.html"].decode().replace('<link rel="stylesheet" href="styles.css">','<style>'+entries["styles.css"].decode()+'</style>').replace('<script defer src="app.js"></script>','').replace("</body>",'<script>'+entries["app.js"].decode()+'</script></body>')
            entries["standalone.html"]=html.encode()
            entries["example-scenario.json"]=(json.dumps({"name":"Workshop example","days":30,"solar_kwp":1.8,"sun_hours":3,"performance_factor":.8,"loads":[{"label":"Lighting","watts":120,"hours":5,"quantity":4},{"label":"Equipment","watts":450,"hours":4,"quantity":2}]},indent=2)+"\n").encode()
        entries["asset-manifest.json"]=(json.dumps({"opportunity":oid,"version":"0.1.0","origin":"original AI-assisted work; no external creative assets bundled","members":{k:{"sha256":sha(v),"bytes":len(v)} for k,v in entries.items()}},indent=2)+"\n").encode()
        with zipfile.ZipFile(p,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
            for n,b in sorted(entries.items()):
                zi=zipfile.ZipInfo(n,(2026,12,30,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=0o100644<<16;z.writestr(zi,b)
        with zipfile.ZipFile(p) as z:assert z.testzip() is None and set(z.namelist())==set(entries)
        files[p.relative_to(ROOT).as_posix()]={"sha256":sha(p.read_bytes()),"bytes":p.stat().st_size,"member_count":len(entries),"zip_integrity":"PASS"}
    dest=ROOT/"products/evidence"
    manifest={"batch":"design018","date":"2026-12-30","stage":"prototype","validation":"Actual local HTTP, JavaScript and native FFmpeg plus PDF and PNG checks; no independent or commercial acceptance.","files":files}
    def version(cmd):return subprocess.check_output(cmd,text=True,stderr=subprocess.STDOUT).splitlines()[0]
    proof={"batch":"design018","date":"2026-12-30","environment":{"platform":"Linux workspace","Python":sys.version.split()[0],"Node":version(["node","--version"]),"FFmpeg":version(["ffmpeg","-version"]),"Inkscape":version(["inkscape","--version"])},"scope":"Local app behavior and native video export and print format checks; no physical print, device-wide or independent review.","checks":checks,"artifacts":files}
    for name,data in [("manifest",manifest),("native-tests",proof)]:
        (dest/f"batch-design018-{name}.json").write_text(json.dumps(data,indent=2)+"\n")
    print(json.dumps(files,indent=2))
if __name__=="__main__":pack()
