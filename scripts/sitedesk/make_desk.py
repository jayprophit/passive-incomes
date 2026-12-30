"""Assemble four self-contained registers and one integrated supervisor edition."""
from hashlib import sha256
import csv
from io import BytesIO, StringIO
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from sheets import SHEETS, BUNDLE, JOBS, REPORTS, HIRE, DIARY
from validation import validate

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PROOF=ROOT/"products/evidence"
EDITIONS=[*SHEETS,BUNDLE]
TOOLS={"OP-195":"products/OP-195/OP-195_Site_Diary.zip","OP-307":"products/OP-307/OP-307_Equipment_Hire_Board.zip"}
MODELS={JOBS:("OP-307","EquipmentHire.html"), REPORTS:("OP-195","SiteDiary.html")}


def meta(data):
    return {"sha256":sha256(data).hexdigest(),"bytes":len(data)}


def packed(obj):
    return (json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode()


def paths(oid):
    name="Site_Desk" if oid==BUNDLE else SHEETS[oid]["slug"]
    return f"products/{oid}/{oid}_{name}.zip",f"products/{oid}/{name}.pdf"


def configuration(oid):
    forms=SHEETS if oid==BUNDLE else {oid:SHEETS[oid]}
    records={}
    for key,s in forms.items():
        cols=[field[0] for field in s["fields"]]
        records[key]=[dict(zip(cols,row,strict=True)) for row in s["example"]]
    items=[{k:r[k] for k in ("ref","site","item","quantity","due","issued","returned")}
           for r in HIRE["records"]] if JOBS in forms else []
    doc={"format":"site-desk/1","ref":"Demo-41","review":"2027-02-15","sample":True,"sheets":records,"hires":items}
    spec={"forms":forms,"example":doc}
    validate(doc,spec)
    return spec


def adapter(code):
    """Use the original exported validator directly from each archived download."""
    source,name=MODELS[code]
    with ZipFile(ROOT/TOOLS[source]) as z:
        raw=z.read(name)
    if raw!=(ROOT/"products"/source/"source"/name).read_bytes():
        raise ValueError("Validator source differs from the original download")
    body=raw.decode()
    if body.count('<script id="model">')!=1:
        raise ValueError("Original import model missing")
    return body.partition('<script id="model">')[2].partition("</script>")[0]


def server():
    """Use the original loopback handler without breaking Staybook's published archive hashes."""
    source=(HERE.parent/"staybook/server.py").read_text(encoding="utf-8")
    head=source[source.index("import argparse"):source.index("TOKEN =")]
    body=source[source.index("class Handler("):]
    return ('"""Site Desk local archive. Run beside validation.py, forms.json and index.html."""\n'+
            head.replace("import unicodedata\n","").replace("from datetime import date,","from datetime import")+
            'from validation import validate, require as expect\nMAX_BYTES = 2 * 1024 * 1024\n\n\n'+
            body.replace("Staybook.sqlite3","SiteDesk.sqlite3").replace("default=8212","default=8198")).encode()


def guide(oid,spec):
    text="""# Site Desk

Extract the folder and open **index.html** in a browser with JavaScript. Try the fictional example for 15 February 2027. Start with **New file** for your own records. Set the file code and review date under **Review date and files**, then apply the settings. The included PDF is a separate fillable form with manual totals.

## File handling

- Use **Save JSON** before closing, then **Open JSON** in the same edition. Each backup includes every register in that edition. Example records stay labelled. The page has no autosave.
- **Export CSV** and **Print view** respect the current filter. Heading totals and hire notes cover the full register. Import reference columns as text to keep leading zeros. The CSV templates use column labels only. JSON is the editable format.
- Enter short codes using A–Z, digits, hyphens, dots and underscores, starting with a letter or digit. Codes have a 20-character limit and ignore letter case when matching. Keep single-line notes to 500 characters. Each register accepts 150 entries. Backup limit is 2 MiB.
- Overdue means before the selected review date. Tomorrow through day seven are counted separately from today. Use the filter to show all three groups. Future entries and earlier records for an updated pair stay visible in the full list.
"""
    for k,s in spec["forms"].items():
        text+=f"""
## {k} · {s['title']}

{s['hint']}

**Example check** — {s['check']}

{s['boundary']}
"""
    if JOBS in spec["forms"]:
        text+="""
## Load an Equipment Hire Board backup

Choose **Load hire board** on Jobs. The OP-307 export supplies issued and returned records. Site Desk keeps only the job, item, hire reference, quantity and relevant dates. A unit counts as out from its issue date until the day before return. Planned and cancelled hires are excluded. Loading a board replaces the entire hire snapshot. Reimport after changes. Unmatched hires are listed separately from job totals.

Enter a positive plan and a completed count between zero and the plan. Both must be whole numbers up to 999999. Progress is rounded down to a whole percentage. A fully recorded job stays open until you enter its finish date.
"""
    if REPORTS in spec["forms"]:
        text+="""
## Start from a Site Diary backup

Choose **Start from diary** on Reports. The OP-195 export supplies the date, site code and handover text. If the handover is empty, the progress text is used. Long notes are rejected without truncation. Confirm the meaning, give it a unique report reference, owner and follow-up date, then keep the entry. Enter the outcome and closure date together. Each import creates a draft, never an automatic update.
"""
    if oid==BUNDLE:
        text+="""
## Supervisor edition

Jobs and reports share the job reference. Enter J-41 on both to see open actions alongside the job. Changing a code does not rename linked entries. Review unmatched actions and hires after edits. Training and maintenance use their own identifiers. The components folder preserves the exact six standalone downloads, including the diary and hire board. Open the top-level index.html to use all four registers together. You do not need to install the components.
"""
    return text+"""
## Optional local archive

From the extracted folder, run **python3 server.py --port 0** or **py -3 server.py --port 0** with Python 3.10 or later. Open the printed 127.0.0.1 address. Save a snapshot, refresh the page and open the version to confirm recovery. Each save adds a new copy to SiteDesk.sqlite3. Stop with Ctrl+C and keep separate JSON backups.

Use a private computer. Local snapshots and project files are unencrypted. The server has no logins. Keep staff identities, precise locations, contracts and confidential details outside these files. These are prototype administrative records. No notifications, cloud transfers, safety approvals or training certifications are issued.
"""


def sources(oid):
    spec=configuration(oid)
    title="Supervisor bundle" if oid==BUNDLE else SHEETS[oid]["title"]
    read=lambda name:(HERE/name).read_text(encoding="utf-8")
    models="\n".join(adapter(k) for k in spec["forms"] if k in MODELS)
    page=read("index.html")
    for key,val in [("TITLE",title),("SPEC",json.dumps(spec,ensure_ascii=False).replace("<",r"\u003c")),
                    ("MODELS",models),("DESK",read("desk.js")),("APP",read("ui.js"))]:
        page=page.replace("@@"+key+"@@",val)
    out={"index.html":page.encode(),"forms.json":packed(spec),"example.json":packed(spec["example"]),
         "server.py":server(),"validation.py":(HERE/"validation.py").read_bytes(),
         "README.md":guide(oid,spec).encode(),"LICENSE.txt":(ROOT/"LICENSE").read_bytes()}
    for k,form in spec["forms"].items():
        csvfile=StringIO(newline="")
        csv.writer(csvfile).writerow([field[1] for field in form["fields"]])
        out["templates/"+form["slug"]+".csv"]=csvfile.getvalue().encode()
    if JOBS in spec["forms"]:
        out["practice/hire.json"]=packed(HIRE)
    if REPORTS in spec["forms"]:
        out["practice/diary.json"]=packed(DIARY)
    return out


def components(oid):
    if oid!=BUNDLE:
        return {}
    paths_to_include=[*TOOLS.values(),*(paths(k)[0] for k in SHEETS)]
    return {"components/"+Path(p).name:p for p in paths_to_include}


def build():
    from worksheets import draw
    manifest={"batch":"sitedesk","date":"2026-12-30","stage":"prototype",
              "files":{},"forms":{},"adapter_sources":{p:meta((ROOT/p).read_bytes()) for p in TOOLS.values()}}
    for oid in EDITIONS:
        path,pdf=paths(oid)
        (ROOT/path).parent.mkdir(parents=True,exist_ok=True)
        raw=draw(configuration(oid)["forms"])
        (ROOT/pdf).write_bytes(raw)
        manifest["forms"][pdf]=meta(raw)
        parts=components(oid)
        data=sources(oid)
        data.update({name:(ROOT/p).read_bytes() for name,p in parts.items()})
        data[Path(pdf).name]=raw
        index={"opportunity":oid,"version":"1","members":{k:meta(v) for k,v in sorted(data.items())}}
        data["asset-manifest.json"]=packed(index)
        buf=BytesIO()
        with ZipFile(buf,"w") as z:
            for name,content in sorted(data.items()):
                item=ZipInfo(name,(2026,12,30,0,0,0))
                item.create_system=3
                item.external_attr=0o100644<<16
                z.writestr(item,content,compress_type=ZIP_DEFLATED,compresslevel=9)
        blob=buf.getvalue()
        (ROOT/path).write_bytes(blob)
        manifest["files"][path]={**meta(blob),"member_count":len(data),"components":parts}
    (PROOF/"batch-sitedesk-manifest.json").write_bytes(packed(manifest))


if __name__=="__main__":
    build()
