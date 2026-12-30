"""Build six editions from the same forms and calculations. Only PDF generation needs ReportLab."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from catalogue import CURRENCIES, SPECS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EVIDENCE = ROOT / "products/evidence"
SUITE = "Staybook"
EDITIONS = [*SPECS, SUITE]


def packed(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False)+"\n").encode()


def fingerprint(data):
    return {"sha256":sha256(data).hexdigest(), "bytes":len(data)}


def config(code):
    return {"currencies":CURRENCIES, "forms":SPECS if code == SUITE else {code:SPECS[code]}}


def paths(code):
    if code == SUITE:
        return "products/staybook/Staybook.zip", "products/staybook/Staybook.pdf"
    name = SPECS[code]["slug"]
    return f"products/{code}/{code}_{name}.zip", f"products/{code}/{name}.pdf"


def example(code):
    sheets = {}
    for oid, form in config(code)["forms"].items():
        keys = [f[0] for f in form["fields"]]
        sheets[oid] = [dict(zip(keys, row, strict=True)) for row in form["sample"]]
    return {"format":"staybook/1", "ref":"Quay-4", "currency":"GBP", "sample":True, "sheets":sheets}


def guide(code):
    title = "Five sheets for one stay" if code == SUITE else SPECS[code]["name"]
    pdf = Path(paths(code)[1]).name
    intro = f"""# Staybook · {title}

Unzip the folder. Open **index.html** in a browser with JavaScript enabled. Choose **Try example** to use the fictional Quay-4 file. Check your results below. Choose **New file** for your own entries.

For paper or a compatible PDF reader, open **{pdf}**. Fill the blank pages and save a copy. The worked examples follow the blank pages. PDF totals are manual. The browser calculates and exports records separately.

1. Set a neutral unit reference under **File and exports**. Choose one currency if shown and apply the settings before entering amounts. Currency labels do not convert values.
2. Choose **Add entry**, enter a unique reference and select **Keep entry**. Complete or cancel each entry before switching sheets. You can undo the most recent change.
3. Choose **Save JSON** before closing. Reopen that file with **Open JSON** in this same edition. Each saved file includes the whole project. Practice data stays labelled.
4. Use **Export sheet CSV** or **Print sheet** for the current sheet. Keep the JSON as your editable copy. Import reference columns as text in a spreadsheet to retain leading zeros.

Use at most 150 entries per sheet and projects up to 2 MiB. Dates run from 1900 through 2199. References use 1–20 letters A–Z, digits, dots, hyphens or underscores, starting with a letter or digit. Case alone cannot distinguish two references. Enter positive decimal amounts with a point and up to two decimal places.
"""
    if code == SUITE:
        intro += """
**Copy to statement** copies one stay as a charge, dated on arrival. A matching reference opens the existing statement instead. A warning flags matching references with different dates, types or amounts. Separate references have no link. Compare both entries before relying on the total. If you change or remove either entry, reconcile the other yourself. Use the combined edition from the start to keep all five sheets in one project.
"""
    for oid, form in config(code)["forms"].items():
        intro += f"""
## {oid} · {form['name']}

{form['guide']}

**Practice check** — {form['check']}

{form['boundary']}
"""
    return intro + """
## Optional local archive

On a computer with Python 3.10 or later, run **python3 server.py** from the extracted folder. On Windows use **py -3 server.py**. Open the exact address printed in the terminal. Use **Save snapshot** and **Open snapshot** to keep and retrieve versions in **Staybook.sqlite3** alongside the app. Stop with Ctrl+C. Use **--port 0** for a free port.

Keep the page, forms.json and server.py together. The archive binds to 127.0.0.1 and has no user accounts or encryption. Anyone with local access may be able to read it. Keep the folder private and offline. Save a separate JSON backup. Leave out identities, addresses, access codes, medical information and sensitive records. No automatic saving, cloud synchronisation or payment processing.

Prototype. Test with fictional data in your own viewer and browser before use. The MIT licence is in LICENSE.txt.
"""


def source_members(code):
    spec = config(code)
    title = "Five sheets" if code == SUITE else SPECS[code]["name"]
    page = (HERE/"index.html").read_text(encoding="utf-8").replace("@@TITLE@@",title)
    inline = json.dumps(spec, ensure_ascii=False, separators=(",",":")).replace("<",r"\u003c")
    page = page.replace("@@SPEC@@",inline)
    for tag in ("model","app"):
        source = (HERE/(tag+".js")).read_text(encoding="utf-8")
        page = page.replace("@@"+tag.upper()+"@@",source)
    return {"index.html":page.encode(), "server.py":(HERE/"server.py").read_bytes(),
            "forms.json":packed(spec), "example.json":packed(example(code)),
            "README.md":guide(code).encode(), "LICENSE.txt":(ROOT/"LICENSE").read_bytes()}


def archive(code, pdf, components):
    members = source_members(code)
    members[Path(paths(code)[1]).name] = pdf
    index = {"edition":code,"format":"staybook/1","components":components,
             "members":{name:fingerprint(data) for name,data in sorted(members.items())}}
    members["asset-manifest.json"] = packed(index)
    out = BytesIO()
    with ZipFile(out, "w") as z:
        for name, data in sorted(members.items()):
            info = ZipInfo(name,(2026,12,30,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info,data,compress_type=ZIP_DEFLATED,compresslevel=9)
    return out.getvalue(),len(members)


def build():
    from paper import draw
    files, previews, pins = {}, {}, {}
    for code in EDITIONS:
        zp, pp = paths(code)
        (ROOT/zp).parent.mkdir(parents=True,exist_ok=True)
        pdf = draw(config(code)["forms"])
        (ROOT/pp).write_bytes(pdf)
        previews[pp] = fingerprint(pdf)
        data, count = archive(code,pdf,pins if code == SUITE else {})
        (ROOT/zp).write_bytes(data)
        files[zp] = {**fingerprint(data),"member_count":count}
        if code != SUITE:
            pins[code] = {"path":zp,"sha256":files[zp]["sha256"]}
    manifest = {"batch":"staybook","date":"2026-12-30","stage":"prototype",
                "scope":"Five accommodation tools and a combined edition using the same components.",
                "files":files,"previews":previews,"combined_sources":pins}
    (EVIDENCE/"batch-staybook-manifest.json").write_bytes(packed(manifest))


if __name__ == "__main__":
    build()
