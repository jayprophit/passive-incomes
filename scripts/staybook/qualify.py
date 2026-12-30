"""Local native form check. Load the PDFs from the same archives that users download."""
import json
from pathlib import Path
from zipfile import ZipFile
import fitz
import reportlab
from make_staybook import ROOT, EVIDENCE, EDITIONS, config, paths, packed, fingerprint
from paper import draw


def require(condition, message):
    if not condition:
        raise ValueError(message)


def inspect(code, manifest):
    zip_path, pdf_path = paths(code)
    forms = config(code)["forms"]
    with ZipFile(ROOT/zip_path) as z:
        raw = z.read(Path(pdf_path).name)
    require(raw == (ROOT/pdf_path).read_bytes() == draw(forms), "PDF source mismatch")
    require(fingerprint(raw) == manifest["previews"][pdf_path], "PDF hash mismatch")
    require(fingerprint((ROOT/zip_path).read_bytes())["sha256"] == manifest["files"][zip_path]["sha256"],
            "Package hash mismatch")
    fields = {}
    with fitz.open(stream=raw,filetype="pdf") as doc:
        require(len(doc) == len(forms)*2,"Missing pages")
        for i,page in enumerate(doc):
            oid = list(forms)[i % len(forms)]
            require(abs(page.rect.width-595.28)<.1 and abs(page.rect.height-841.89)<.1,"Page size")
            require(oid in page.get_text() and forms[oid]["name"] in page.get_text(),"Page label")
            for block in page.get_text("blocks"):
                require(page.rect.contains(fitz.Rect(block[:4])),"Text bounds")
            widgets = list(page.widgets())
            expected = 46 if oid=="OP-212" else 45
            require(len(widgets) == (expected if i<len(forms) else 0),"Field count")
            boxes = []
            for w in widgets:
                require(w.field_name not in fields and not w.field_value,"Duplicate or pre-filled field")
                require(page.rect.contains(w.rect) and not any(w.rect.intersects(r) for r in boxes),"Field bounds")
                boxes.append(w.rect)
                fields[w.field_name] = "X"+str(len(fields)+1)
                w.field_value = fields[w.field_name]
                w.update()
            require(page.get_pixmap().width > 590,"Page raster")
        copy = doc.tobytes()
    reopened = {}
    with fitz.open(stream=copy,filetype="pdf") as doc:
        for page in doc:
            words = {w[4] for w in page.get_text("words")}
            for widget in page.widgets():
                require(widget.field_value in words, "Value missing from page")
                reopened[widget.field_name] = widget.field_value
    require(fields == reopened, "Reopened field values differ")
    return {"pages_rendered":2*len(forms),"blank_pages":len(forms),
            "field_values_saved_and_reopened":len(fields),"pdf_sha256":fingerprint(raw)["sha256"]}


if __name__ == "__main__":
    manifest = json.loads((EVIDENCE/"batch-staybook-manifest.json").read_bytes())
    report = {"date":"2026-12-30","libraries":{"PyMuPDF":fitz.VersionBind,"ReportLab":reportlab.Version},
              "artifacts":manifest["files"],"editions":{k:inspect(k,manifest) for k in EDITIONS},
              "scope":"A4 size, labels, text bounds, distinct blank fields, non-overlapping field rectangles, raster rendering, save and read back every field in memory. Combined edition repeats the standalone sheets.",
              "pending":"Physical print, other viewers, device tests, independent and commercial acceptance."}
    (EVIDENCE/"batch-staybook-native-tests.json").write_bytes(packed(report))
    print(report["editions"])
