"""Check every worksheet in the actual downloads and compare combined and individual pages."""
import json
from pathlib import Path
from zipfile import ZipFile
import fitz
import reportlab
from make_desk import ROOT, PROOF, EDITIONS, paths, configuration, packed, meta
from sheets import BUNDLE
from worksheets import draw


def check(ok,reason):
    if not ok:
        raise ValueError(reason)


def qualify():
    manifest=json.loads((PROOF/"batch-sitedesk-manifest.json").read_bytes())
    results={}
    individual={}
    for oid in EDITIONS:
        path,pdf=paths(oid)
        forms=configuration(oid)["forms"]
        with ZipFile(ROOT/path) as z:
            data=z.read(Path(pdf).name)
        check(data==(ROOT/pdf).read_bytes()==draw(forms),"Drawing source mismatch")
        check(meta(data)==manifest["forms"][pdf],"PDF digest mismatch")
        check(meta((ROOT/path).read_bytes())["sha256"]==manifest["files"][path]["sha256"],"ZIP mismatch")
        fields={}
        with fitz.open(stream=data,filetype="pdf") as doc:
            check(len(doc)==len(forms),"One page per register")
            for page,code in zip(doc,forms,strict=True):
                check(code in page.get_text() and forms[code]["title"] in page.get_text(),"Wrong page")
                check(abs(page.rect.width-595.276)<.1 and abs(page.rect.height-841.89)<.1,"A4")
                for block in page.get_text("blocks"):
                    check(page.rect.contains(fitz.Rect(block[:4])),"Text clipped")
                boxes={}
                for field in page.widgets():
                    name=field.field_name
                    check(name not in fields and not field.field_value,"Prefilled or duplicate")
                    check(page.rect.contains(field.rect) and not any(b.intersects(field.rect) for b in boxes.values()),
                          "Overlapping or off-page fields")
                    boxes[name]=field.rect
                    fields[name]="X"+str(len(fields)+1)
                    field.field_value=fields[name]
                    field.update()
                check(len(boxes)>=20 and page.get_pixmap().width>=595,"Fields or raster missing")
                if oid==BUNDLE:
                    check(boxes==individual[code],"Combined layout differs")
                else:
                    individual[code]=boxes
            copy=doc.tobytes()
        reopened={}
        with fitz.open(stream=copy,filetype="pdf") as doc:
            for page in doc:
                words={w[4] for w in page.get_text("words")}
                for field in page.widgets():
                    check(field.field_value in words,"Missing appearance")
                    reopened[field.field_name]=field.field_value
        check(fields==reopened,"Lost field value")
        results[oid]={"pages":len(forms),"fields_saved_and_reopened":len(fields),"pdf_sha256":meta(data)["sha256"]}
    report={"date":"2026-12-30","artifacts":manifest["files"],"editions":results,
            "libraries":{"PyMuPDF":fitz.VersionBind,"ReportLab":reportlab.Version},
            "scope":"Printed layout size, text and widget bounds, rasterisation and round-trip on in-memory copies of the archived forms. Combined pages reuse the individual layouts.",
            "open":"Physical print, additional readers, hardware, accessibility, independent review and buyer trials."}
    (PROOF/"batch-sitedesk-native-tests.json").write_bytes(packed(report))
    print({k:r["fields_saved_and_reopened"] for k,r in results.items()})


if __name__=="__main__":
    qualify()
