"""Generate the two original Field Lab ZIPs, along with content and archive hashes."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import plot

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRODUCTS = {
    "OP-096": ("labels", "Plotmarks", "GARDEN DRAWINGS",
               "Create a mixed sheet of plant markers. Add your own names, check the fit and take the SVG into a vector editor."),
    "OP-105": ("bridge", "Paper Bridge Lab", "CLASSROOM INVESTIGATION",
               "Which shape moves least under the same five cards? Try the paper bridges, measure the drop and compare your results.")
}
GUIDES = {
    "OP-096": """# Plotmarks

Open Plotmarks.pdf and print it at 100% on A4 landscape. Check the 50 mm reference on page one. Try your longest name on page two before committing to a layout. The grey rectangle shows the sheet boundary on the paper reference only.

## Pick a workflow

- For names, open index.html in a full browser. Enter your own labels or try the examples. Download the labelled SVG and reopen it in your editor. The lettering is editable. Compare its fit with the source preview because fonts differ. Use shorter names if the type looks crowded.
- For blank individual parts, choose stake, paddle or tag in the profiles folder. SVG and DXF contain the same nominal outlines. The sheet files have three stakes, two paddles and a tag within a 210 × 148 mm drawing area. The DXF geometry sits inside that area with margins. Some readers zoom to the objects rather than the sheet.
- The SVG origin is at the top left. The DXF origin is at the bottom left. Import both at one drawing unit per millimetre. The 90 × 34 mm tag has one 6 mm hole, centred 11 mm from the left and 17 mm from the top. Check these dimensions after import.

OUTLINE and HOLES hold closed geometry. Only the custom SVG adds LETTERING. Check that your editor keeps these groups separate. The designs omit machine settings, material allowances and toolpaths. No material, tooling, cut accuracy or outdoor durability has been tested. Arrange a physical review before manufacture.
""",
    "OP-105": """# Paper Bridge Lab

Open Paper-Bridge-Lab.pdf. Give learners the first two pages and keep the third for revision. Try to predict the result before measuring. You can run the whole activity on paper.

## Using the recorder

Open index.html in a full browser. Start with the 180 mm gap. Measure the unloaded and loaded heights at the same mark. Enter the difference in millimetres, using the matching row and trial number. Keep the original readings on page two. A blank means a missing or invalid measurement. A zero means you observed no drop. The recorder accepts whole drops of 0 to 100 mm. Keep any larger or unexpected readings on paper and review your method.

The recorder needs three readings to report a mean and range for a shape. It compares unrounded sums after all nine entries. Download the CSV for a spreadsheet or save a project file to resume. Save the first comparison and clear the grid before changing the gap. Record the same nine trials at 150 or 120 mm to test what happens when you change one more variable.

Try sample results loads the invented readings on page three. The means should be 25.0, 10.0 and 6.0 mm. The ranges should be 3, 2 and 2 mm. Even if edited, this example stays labelled as practice until you clear the trials or open another project.

## For adults leading the activity

Look for three skills. Can the learner control the gap, load and timing? Can they distinguish the mean from the range? Can they state a conclusion with numbers and a limit? A small measured drop at a given load does not establish a failure load. Discuss why an unsuccessful trial needs a note. Ask what other explanations might fit results with overlapping ranges.

Use the same type of paper for every bridge. A visible crease or previously loaded sheet can affect a repeat. Use only the paper model and light cards in this activity. Classroom suitability and the physical experiment still need a supervised trial. Do not include pupils' names or personal information in saved work.
"""
}
COMMON = """
## Project files and optional local archive

Save project file downloads JSON. Open project file replaces the visible values. Save first if you want to keep them. The files stay on your device. No account is needed. If a mobile file preview does not run scripts, use the PDF or open the extracted page in a full browser.

For local version history, extract the whole folder to a writable directory. Run `python3 server.py` or `py -3 server.py` with Python 3.10 or later and open the local address printed in the terminal. Save a new copy adds a dated snapshot. Choose a copy and press Load copy to revisit it. Stop with Ctrl+C. The server stores unencrypted data in the product's SQLite file beside server.py. Keep it on a trusted device. Back up that file with the server stopped. Remove it to clear the archive when you no longer need the copies.

The original materials include the licence in LICENSE.txt. This prototype does not include commercial approval or independent verification.
"""


def digest(b):
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}


def encode(data):
    return (json.dumps(data, indent=2, ensure_ascii=False)+"\n").encode()


def page(code):
    key,title,category,intro=PRODUCTS[code]
    text=(HERE/"shell.html").read_text(encoding="utf-8")
    for name,value in (("CODE",code),("TITLE",title),("CATEGORY",category),("INTRO",intro),
                       ("BODY",(HERE/(key+".html")).read_text(encoding="utf-8")),
                       ("JS",(HERE/(key+".js")).read_text(encoding="utf-8")),
                       ("SVG",plot.svg("sheet").decode().split("\n",1)[1]),
                       ("POSITIONS",json.dumps(plot.geometry("sheet")[-1])),
                       ("NAMES",json.dumps(plot.NAMES))):
        text=text.replace("@@"+name+"@@",value)
    if "@@" in text:
        raise ValueError("Unpopulated template variable")
    return text.encode()


def parts(code):
    files={"index.html":page(code),"server.py":(HERE/"server.py").read_bytes(),
           "product.txt":(code+"\n").encode(),"README.md":(GUIDES[code]+COMMON).encode(),
           "LICENSE.txt":(ROOT/"LICENSE").read_bytes()}
    if code=="OP-096":
        for name in (*plot.PROFILES,"sheet"):
            files[f"profiles/{name}.dxf"]=plot.dxf(name)
            files[f"profiles/{name}.svg"]=plot.svg(name)
        files["dimensions.json"]=encode({"units":"mm","origin":"upper left",
            "profiles":{name:dict(zip(("width","height","outline","circles"),spec))
                        for name,spec in plot.PROFILES.items()},"sheet_size":[210,148],"placement":plot.SHEET})
    return files


def build():
    from printouts import bridges, markers
    manifest={"batch":"fieldlab","date":"2026-12-29","stage":"prototype",
              "validation":"Software and file checks only. No physical, classroom, independent or commercial acceptance.",
              "files":{},"previews":{}}
    for code,(pdf,fn) in {"OP-096":("Plotmarks.pdf",markers),"OP-105":("Paper-Bridge-Lab.pdf",bridges)}.items():
        files=parts(code)
        files[pdf]=fn()
        files["asset-manifest.json"]=encode({"opportunity":code,"members":{k:digest(v) for k,v in sorted(files.items())}})
        path=ROOT/"products"/code/(code+"_"+PRODUCTS[code][1].replace(" ","_")+".zip")
        path.parent.mkdir(exist_ok=True)
        preview=path.with_name(pdf)
        preview.write_bytes(files[pdf])
        manifest["previews"][preview.relative_to(ROOT).as_posix()]=digest(files[pdf])
        with ZipFile(path,"w") as z:
            for name,value in sorted(files.items()):
                entry=ZipInfo(name,(2026,12,29,0,0,0))
                entry.external_attr=0o100644 << 16
                z.writestr(entry,value,compress_type=ZIP_DEFLATED,compresslevel=9)
        with ZipFile(path) as z:
            if z.testzip() is not None:
                raise ValueError("Bad package "+code)
        manifest["files"][path.relative_to(ROOT).as_posix()]={**digest(path.read_bytes()),"member_count":len(files)}
    (ROOT/"products/evidence/batch-fieldlab-manifest.json").write_bytes(encode(manifest))
    print(json.dumps(manifest["files"],indent=2))


if __name__=="__main__":
    build()
