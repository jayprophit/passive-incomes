#!/usr/bin/env python3
"""Add original lightweight 3D interchange samples (GLB/GLTF/OBJ/3MF) to existing packs.

Rewrites only OP-100 and OP-251 ZIP artifacts by appending sample files, preserves
all existing member bytes, updates READMEs/registry notes and batch-007 manifest.
"""
from __future__ import annotations
import base64, hashlib, json, shutil, struct, tempfile, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRODUCTS = ROOT / "products"
FIXED = (2026, 12, 29, 0, 0, 0)
VERTS = [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
TRIS = [(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(2,3,7),(2,7,6),(1,2,6),(1,6,5),(3,0,4),(3,4,7)]
INDICES = [i for tri in TRIS for i in tri]


def bin_buffer():
    pos = b"".join(struct.pack("<3f", *v) for v in VERTS)
    idx = b"".join(struct.pack("<H", i) for i in INDICES)
    return pos + idx, pos, idx


def gltf_dict(buf_uri=True):
    raw, pos, idx = bin_buffer()
    doc = {
        "asset": {"version": "2.0", "generator": "passive-incomes original-cube generator"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": "OriginalUnitCube"}],
        "meshes": [{"name": "OriginalUnitCube", "primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "mode": 4}]}],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": 8, "type": "VEC3", "min": [-1.0, -1.0, -1.0], "max": [1.0, 1.0, 1.0]},
            {"bufferView": 1, "componentType": 5123, "count": 36, "type": "SCALAR"},
        ],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 0, "byteLength": len(pos), "target": 34962},
            {"buffer": 0, "byteOffset": len(pos), "byteLength": len(idx), "target": 34963},
        ],
        "buffers": [{"byteLength": len(raw)}],
    }
    if buf_uri:
        doc["buffers"][0]["uri"] = "data:application/octet-stream;base64," + base64.b64encode(raw).decode()
    return doc


def make_glb():
    raw, _, _ = bin_buffer()
    doc = gltf_dict(buf_uri=False)
    js = json.dumps(doc, separators=(",", ":")).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    raw += b"\x00" * ((4 - len(raw) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(raw)
    return b"glTF" + struct.pack("<II", 2, total) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(raw), b"BIN\x00") + raw


def make_obj():
    lines = ["# Original unit cube sample (educational; no material/UVs)", "o OriginalUnitCube"]
    for x, y, z in VERTS:
        lines.append(f"v {x:.6f} {y:.6f} {z:.6f}")
    for a, b, c in TRIS:
        lines.append(f"f {a+1} {b+1} {c+1}")
    return "\n".join(lines) + "\n"


def make_3mf():
    ns = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
    verts = "".join(f'<vertex x="{x}" y="{y}" z="{z}"/>' for x, y, z in VERTS)
    tris = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in TRIS)
    model = f'''<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" xmlns="{ns}">
 <metadata name="Title">Original unit cube sample</metadata>
 <metadata name="Description">Educational mesh only; not manufacturing-certified</metadata>
 <resources><object id="1" type="model"><mesh><vertices>{verts}</vertices><triangles>{tris}</triangles></mesh></object></resources>
 <build><item objectid="1"/></build>
</model>
'''
    ct = '''<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
 <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
 <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>
'''
    rels = '''<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>
'''
    return {"[Content_Types].xml": ct, "_rels/.rels": rels, "3D/3dmodel.model": model}


def zi(name):
    info = zipfile.ZipInfo(name, date_time=FIXED); info.compress_type = zipfile.ZIP_DEFLATED; info.external_attr = 0o644 << 16; return info


def add_to_zip(op, additions):
    prod = PRODUCTS / op; art = next(prod.glob("*.zip"))
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        with zipfile.ZipFile(art) as z:
            old = {n: z.read(n) for n in z.namelist() if not n.endswith("/")}
        old.update(additions)
        with zipfile.ZipFile(art, "w", zipfile.ZIP_DEFLATED) as z:
            for name in sorted(old):
                z.writestr(zi(name), old[name])
    return art


def main():
    glb = make_glb(); gltf = json.dumps(gltf_dict(True), indent=2).encode() + b"\n"; obj = make_obj().encode()
    readme_txt = b"Original unit cube sample in GLB, GLTF and OBJ. Generated from original coordinates; not engine-tested.\n"
    art100 = add_to_zip("OP-100", {"game-assets/models/cube.glb": glb, "game-assets/models/cube.gltf": gltf, "game-assets/models/cube.obj": obj, "game-assets/models/README.txt": readme_txt})
    threemf = make_3mf()
    art251 = add_to_zip("OP-251", {"cad/samples/cube.3mf": None} if False else {"cad/samples/cube.3mf.marker": b""}) if False else None
    # 3MF is itself a ZIP: embed as file bytes inside OP-251 zip
    import io
    bio = io.BytesIO()
    with zipfile.ZipFile(bio, "w", zipfile.ZIP_DEFLATED) as z3:
        for name, text in threemf.items():
            z3.writestr(zi(name), text.encode())
    threemf_bytes = bio.getvalue()
    art251 = add_to_zip("OP-251", {"cad/samples/cube.3mf": threemf_bytes, "cad/samples/README.txt": b"Original unit cube 3MF sample. Educational; not manufacturing-certified or slicer-tested here.\n"})
    # READMEs and registry notes
    notes = {
        "OP-100": "Batch 007 + v3.1.0: added original unit-cube GLB/GLTF/OBJ samples in game-assets/models/ (structural parse validation only; engine import and native-platform qualification outstanding).",
        "OP-251": "Batch 007 + v3.1.0: added original unit-cube 3MF sample in cad/samples/ (container/XML validation only; slicer/print/engineering validation outstanding).",
    }
    for op, note in notes.items():
        r = PRODUCTS / op / "README.md"; s = r.read_text(encoding="utf-8")
        add = f"\n\n## v3.1.0 format additions\n\n{note}\n"
        if "## v3.1.0 format additions" not in s:
            r.write_text(s + add, encoding="utf-8")
    reg = ROOT / "registry" / "built-products.csv"
    import csv
    with reg.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f)); fields = list(rows[0].keys())
    for row in rows:
        if row["Item ID"] in notes and "v3.1.0 format additions" not in row["Notes"]:
            row["Notes"] += " v3.1.0 format additions: GLB/GLTF/OBJ (OP-100) and 3MF (OP-251) unit-cube samples; parse/container checks only, engine/slicer validation outstanding."
    with reg.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    # update batch-007 manifest
    mp = ROOT / "products/evidence/batch-007-manifest.json"; m = json.loads(mp.read_text())
    for op, art in [("OP-100", art100), ("OP-251", art251)]:
        rel = str(art.relative_to(ROOT)); data = art.read_bytes()
        with zipfile.ZipFile(art) as z:
            names = z.namelist(); bad = z.testzip()
        m["files"][rel] = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "member_count": len(names), "zip_integrity": "PASS" if bad is None else "FAIL"}
    mp.write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
    print("updated", art100.name, art251.name)

if __name__ == "__main__":
    main()
