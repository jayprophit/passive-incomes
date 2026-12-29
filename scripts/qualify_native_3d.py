"""Native Blender import qualification; no manufacturing or slicer claim."""
import sys
sys.path.insert(0, "/opt/blender-numpy")
import bpy
import json
import tempfile
import zipfile
from pathlib import Path

root = Path.cwd()
results = []
with tempfile.TemporaryDirectory() as tmp:
    for product, suffix, operator in [
        ("OP-100", ".glb", bpy.ops.import_scene.gltf),
        ("OP-100", ".gltf", bpy.ops.import_scene.gltf),
        ("OP-100", ".obj", bpy.ops.wm.obj_import),
    ]:
        row = {"format": suffix, "pass": False}
        try:
            archives = list((root / "products" / product).glob("*.zip"))
            matches = []
            for archive in archives:
                with zipfile.ZipFile(archive) as z:
                    for name in z.namelist():
                        if Path(name).name == "cube" + suffix:
                            matches.append(z.read(name))
            if len(matches) != 1:
                raise ValueError("Expected exactly one cube sample")
            path = Path(tmp) / ("cube" + suffix)
            path.write_bytes(matches[0])
            bpy.ops.wm.read_factory_settings(use_empty=True)
            status = operator(filepath=str(path))
            meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
            if "FINISHED" not in status or not meshes:
                raise ValueError("No imported mesh")
            for obj in meshes:
                obj.data.calc_loop_triangles()
            triangles = sum(len(o.data.loop_triangles) for o in meshes)
            if triangles != 12:
                raise ValueError(f"Expected 12 triangles, got {triangles}")
            row.update({"pass": True, "triangles": triangles})
        except Exception as exc:
            row["error"] = str(exc)
        results.append(row)
report = {"engine": bpy.app.version_string, "scope": "Blender native import only", "results": results}
out = root / "native-3d-evidence.json"
out.write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
if not all(r["pass"] for r in results):
    raise RuntimeError("Native import qualification failed")
