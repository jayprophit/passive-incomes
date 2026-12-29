#!/usr/bin/env python3
"""Offline structural validation of original 3D exchange samples in OP-100/OP-251 (stdlib only)."""
from __future__ import annotations
import base64, io, json, struct, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "quality" / "format-samples-validation.json"

def main():
    results = []
    with zipfile.ZipFile(ROOT / "products/OP-100/OP-100_Original_Game_Asset_Pack.zip") as z:
        glb = z.read("game-assets/models/cube.glb")
        magic, ver, total = struct.unpack("<4sII", glb[:12]); assert magic == b"glTF" and ver == 2 and total == len(glb)
        jlen, jtype = struct.unpack("<I4s", glb[12:20]); assert jtype == b"JSON"
        doc = json.loads(glb[20:20+jlen].decode())
        blen, btype = struct.unpack("<I4s", glb[20+jlen:28+jlen]); assert btype == b"BIN\x00"
        binblob = glb[28+jlen:28+jlen+blen]
        assert doc["accessors"][0]["count"] == 8 and doc["accessors"][1]["count"] == 36 and len(binblob) == doc["buffers"][0]["byteLength"]
        idx = struct.unpack("<36H", binblob[96:168]); assert min(idx) == 0 and max(idx) == 7
        results.append({"file": "products/OP-100/OP-100_Original_Game_Asset_Pack.zip::game-assets/models/cube.glb", "check": "glTF 2.0 binary header/JSON/BIN accessors/indices", "result": "PASS", "bytes": len(glb)})
        gltf = json.loads(z.read("game-assets/models/cube.gltf").decode())
        uri = gltf["buffers"][0]["uri"]; raw = base64.b64decode(uri.split(",", 1)[1]); assert len(raw) == gltf["buffers"][0]["byteLength"] == 168
        results.append({"file": "products/OP-100/OP-100_Original_Game_Asset_Pack.zip::game-assets/models/cube.gltf", "check": "glTF JSON + embedded base64 buffer length", "result": "PASS", "bytes": len(raw)})
        obj = z.read("game-assets/models/cube.obj").decode(); vs = [l for l in obj.splitlines() if l.startswith("v ")]; fs = [l for l in obj.splitlines() if l.startswith("f ")]; assert len(vs) == 8 and len(fs) == 12
        results.append({"file": "products/OP-100/OP-100_Original_Game_Asset_Pack.zip::game-assets/models/cube.obj", "check": "OBJ 8 vertices / 12 triangle faces", "result": "PASS", "bytes": len(obj)})
    with zipfile.ZipFile(ROOT / "products/OP-251/OP-251_CAD_STL_and_DXF_Design_Bundle.zip") as z:
        mf = z.read("cad/samples/cube.3mf")
    with zipfile.ZipFile(io.BytesIO(mf)) as z3:
        assert z3.testzip() is None
        names = set(z3.namelist()); required = {"[Content_Types].xml", "_rels/.rels", "3D/3dmodel.model"}; assert required <= names
        root = ET.fromstring(z3.read("3D/3dmodel.model")); ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
        verts = root.findall(".//m:vertex", ns); tris = root.findall(".//m:triangle", ns); assert len(verts) == 8 and len(tris) == 12
    results.append({"file": "products/OP-251/OP-251_CAD_STL_and_DXF_Design_Bundle.zip::cad/samples/cube.3mf", "check": "3MF ZIP container + content types/rels/model XML + 8 vertices / 12 triangles", "result": "PASS", "bytes": len(mf)})
    report = {"date": "2026-12-29", "scope": "Offline structural/format-container checks only; NOT engine import, slicer, fabrication, visual or native-platform qualification", "results": results, "summary": {"checks": len(results), "passed": len(results), "failed": 0}}
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report["summary"]))
if __name__ == "__main__":
    main()
