"""Read the published bytes through native file readers. Run separately from stdlib CI."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import subprocess
import sys

import ezdxf
import fitz
from PIL import Image

from build import ROOT, digest, encode
import plot


def inspect_vector(folder, name, archive):
    w,h,outlines,holes,_ = plot.geometry(name)
    for ext in ["dxf","svg"]:
        (folder/(name+"."+ext)).write_bytes(archive.read("profiles/"+name+"."+ext))
    doc=ezdxf.readfile(folder/(name+".dxf"))
    audit=doc.audit()
    assert not audit.errors and not audit.fixes and doc.units==4
    parts=list(doc.modelspace().query("LWPOLYLINE"))
    circles=list(doc.modelspace().query("CIRCLE"))
    assert len(parts)==len(outlines) and len(circles)==len(holes)
    assert len(doc.modelspace()) == len(parts)+len(circles)
    for entity, xy in zip(parts,outlines):
        assert entity.closed and entity.dxf.layer=="OUTLINE"
        assert [(x,h-y) for x,y in entity.get_points("xy")]==xy
    for entity, hole in zip(circles,holes):
        x,y,_=entity.dxf.center
        assert entity.dxf.layer=="HOLES" and (x,h-y,entity.dxf.radius)==hole
    png=folder/(name+".png")
    subprocess.run(["inkscape",str(folder/(name+".svg")),"--export-type=png","--export-dpi=101.6",
                    "--export-filename="+str(png)],check=True,capture_output=True)
    with Image.open(png) as image:
        assert image.size==(w*4,h*4)
        assert image.getchannel("A").getbbox()
        pixels=image.size
    return {"width_mm":w,"height_mm":h,"closed_profiles":len(parts),"circles":len(circles),
            "dxf_units":"mm","dxf_errors":0,"dxf_repairs":0,"inkscape_render_px":list(pixels)}


def inspect_pdf(data, code):
    wide=code=="OP-096"
    with fitz.open(stream=data,filetype="pdf") as pdf:
        assert len(pdf)==(2 if wide else 3)
        proof=[]
        for i,page in enumerate(pdf):
            rect=page.rect
            w,h=(297,210) if wide else (210,297)
            assert abs(rect.width*25.4/72-w)<0.01 and abs(rect.height*25.4/72-h)<0.01
            words=page.get_text("words")
            assert len(words)>50 and all(rect.contains(fitz.Rect(word[:4])) for word in words)
            assert "\ufffd" not in page.get_text() and "■" not in page.get_text()
            pix=page.get_pixmap()
            assert not pix.is_unicolor
            proof.append({"page":i+1,"size_mm":[w,h],"word_boxes_in_bounds":len(words),
                          "rendered_px":[pix.width,pix.height]})
        if wide:
            lines=[item for d in pdf[0].get_drawings() for item in d["items"] if item[0]=="l"]
            assert any(abs((line[2].x-line[1].x)*25.4/72-50)<.001 and line[2].y==line[1].y for line in lines)
        else:
            assert "1.9 cm" in pdf[2].get_text() and "25.0 mm" in pdf[2].get_text()
    return proof


def main():
    if not __debug__:
        raise RuntimeError("Assertions required")
    evidence=ROOT/"products/evidence"
    manifest=json.loads((evidence/"batch-fieldlab-manifest.json").read_bytes())
    report={"batch":"fieldlab","scope":"Linux software validation only. Physical and classroom trials pending.",
            "tools":{"Python":sys.version.split()[0],"ezdxf":ezdxf.__version__,"PyMuPDF":fitz.VersionBind,
                     "Inkscape":subprocess.check_output(["inkscape","--version"],text=True).strip()},
            "artifacts":manifest["files"],"checks":{}}
    with TemporaryDirectory() as tmp:
        for rel,meta in manifest["files"].items():
            path=ROOT/rel
            assert all(meta[k]==v for k,v in digest(path.read_bytes()).items())
            with ZipFile(path) as z:
                assert z.testzip() is None
                code=path.parent.name
                info=report["checks"][code]={}
                if code=="OP-096":
                    info["drawings"]={n:inspect_vector(Path(tmp),n,z) for n in (*plot.PROFILES,"sheet")}
                    info["scale_reference_mm"]=50
                info["pdf"]=inspect_pdf(z.read(next(n for n in z.namelist() if n.endswith(".pdf"))),code)
    assert set(report["checks"])=={"OP-096","OP-105"}
    (evidence/"batch-fieldlab-native-tests.json").write_bytes(encode(report))
    print("PASS: four paired CAD drawings, five A4 pages, scale bar and practice answers")


if __name__=="__main__":
    main()
