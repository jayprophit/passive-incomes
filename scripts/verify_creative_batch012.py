"""Verify pinned Creative Batch 012 public artifacts, internal members and elementary format structure."""
import hashlib, io, json, math, struct, wave, zipfile
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
EXPECTED={"OP-100":4,"OP-244":3,"OP-272":6,"OP-438":8,"OP-448":2,"OP-453":1}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def verify(root=ROOT):
    manifest=json.loads((root/"products/evidence/batch-creative012-manifest.json").read_text())
    checks=json.loads((root/"products/evidence/batch-creative012-native-tests.json").read_text())
    assert checks["artifacts"]==manifest["files"] and set(checks["checks"])==set(EXPECTED)
    actual=set();count=0
    for rel,meta in manifest["files"].items():
        p=root/rel;oid=p.parent.name;actual.add(oid);raw=p.read_bytes()
        assert len(raw)==meta["bytes"] and sha(raw)==meta["sha256"]
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            names=z.namelist()
            assert len(names)==meta["member_count"]==len(set(n.casefold() for n in names))
            assert z.testzip() is None and z.read("LICENSE.txt")== (root/"LICENSE").read_bytes()
            inner=json.loads(z.read("asset-manifest.json"))
            assert inner["opportunity"]==oid and inner["version"]=="0.1.0"
            assert set(inner["members"])==set(names)-{"asset-manifest.json"}
            for name,m in inner["members"].items():
                pp=PurePosixPath(name)
                assert not pp.is_absolute() and ".." not in pp.parts and "\\" not in name
                content=z.read(name);assert len(content)==m["bytes"] and sha(content)==m["sha256"];count+=1
            if oid=="OP-100":
                models=json.loads(z.read("models.json"));assert len(models)==EXPECTED[oid]
                for key in models:
                    b=z.read(key+".glb");assert struct.unpack_from("<4sII",b)==(b"glTF",2,len(b))
                    assert key+".obj" in names and key+".mtl" in names and checks["checks"][oid][key]["godot_glb_scene_instantiation"]
                assert "field-station.blend" in names and "field-preview.png" in names
            elif oid=="OP-244":
                dims=json.loads(z.read("dimensions.json"));assert len(dims)==EXPECTED[oid]
                for key,d in dims.items():
                    b=z.read(key+".stl");n=struct.unpack_from("<I",b,80)[0];assert n>0 and len(b)==84+n*50
                    assert z.read(key+".step").startswith(b"ISO-10303-21")
                    ET.fromstring(z.read(key+"-drawing.svg"));assert checks["checks"][oid][key]["closed_edge_incidence"]
            elif oid=="OP-272":
                svgs=[n for n in names if n.endswith(".svg")];assert len(svgs)==EXPECTED[oid]
                for n in svgs:
                    ET.fromstring(z.read(n));b=z.read(n[:-4]+".png")
                    assert b[:8]==b"\x89PNG\r\n\x1a\n" and struct.unpack_from(">II",b,16)==(1600,1000)
            elif oid=="OP-438":
                items=json.loads(z.read("sounds.json"));assert len(items)==EXPECTED[oid]
                for item in items:
                    key=item["id"]
                    with wave.open(io.BytesIO(z.read(key+".wav"))) as w:
                        assert (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes())==(1,2,48000,item["duration_samples"])
                        pcm=w.readframes(w.getnframes())
                    assert sha(pcm)==checks["checks"][oid][key]["pcm_sha256"]
                    assert z.read(key+".flac")[:4]==b"fLaC" and checks["checks"][oid][key]["flac_matches_pcm"]
            elif oid=="OP-448":
                themes=json.loads(z.read("themes.json"));assert len(themes)==EXPECTED[oid]
                for key in themes:
                    assert z.read(key+".mp4")[4:8]==b"ftyp" and z.read(key+".webm")[:4]==b"\x1a\x45\xdf\xa3"
                    for suffix in (".mp4",".webm"):
                        observed=checks["checks"][oid][key+suffix];assert observed["decoded_frames"]==96 and observed["audio_streams"]==0
            elif oid=="OP-453":
                for name in ("project.godot","example.tscn","test_inventory.gd","addons/field_inventory/plugin.cfg","addons/field_inventory/plugin.gd","addons/field_inventory/inventory.gd"):
                    assert name in names
                    assert z.read(name)==(root/"scripts/creative_batch012/plugin"/name).read_bytes()
                assert checks["checks"][oid]["headless_core"]=="PASS" and checks["checks"][oid]["editor_activation"]=="PASS"
    assert actual==set(EXPECTED)
    print(f"PASS: {len(actual)} immutable creative packages, {count} member hashes and format checks")
    return len(actual),count
if __name__=="__main__":verify()
