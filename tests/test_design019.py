"""Verify exact package members and run the distributed software, not source-tree stand-ins."""
import hashlib,json,pathlib,shutil,subprocess,sys,tempfile,unittest,zipfile,platform,struct
from xml.etree import ElementTree as ET
ROOT=pathlib.Path(__file__).resolve().parents[1]
MAN=json.loads((ROOT/"products/evidence/batch-design019-manifest.json").read_text())
IDS={"OP-275","OP-287","OP-299","OP-443"}
def pkg(oid):return ROOT/next(p for p in MAN["files"] if p.startswith("products/"+oid+"/"))
class Design019(unittest.TestCase):
    def test_exact_packages(self):
        found=set()
        for path,rec in MAN["files"].items():
            data=(ROOT/path).read_bytes()
            self.assertEqual(len(data),rec["bytes"]);self.assertEqual(hashlib.sha256(data).hexdigest(),rec["sha256"])
            with zipfile.ZipFile(ROOT/path) as z:
                self.assertIsNone(z.testzip());m=json.loads(z.read("asset-manifest.json"));found.add(m["opportunity"])
                self.assertEqual(set(z.namelist()),set(m["members"])|{"asset-manifest.json"})
                self.assertEqual(z.read("LICENSE.txt"),(ROOT/"LICENSE").read_bytes().replace(b"\r\n",b"\n"))
                for n,v in m["members"].items():
                    self.assertNotIn("..",pathlib.PurePosixPath(n).parts);self.assertFalse(pathlib.PurePosixPath(n).is_absolute())
                    b=z.read(n);self.assertEqual(len(b),v["bytes"]);self.assertEqual(hashlib.sha256(b).hexdigest(),v["sha256"])
                if m["opportunity"]=="OP-275":
                    meta=json.loads(z.read("dimensions.json"));self.assertEqual(len(meta),3)
                    for k,v in meta.items():
                        root=ET.fromstring(z.read(k+".svg"));self.assertEqual(root.get("width"),str(v["width_mm"])+"mm")
                        self.assertGreaterEqual(v["bounding_box_min_gap_mm"],7)
                        self.assertEqual(z.read(k+".dxf").count(b"LWPOLYLINE"),v["closed_cut_paths"])
                if m["opportunity"]=="OP-287":
                    assets=json.loads(z.read("assets.json"));self.assertEqual(len(assets),3);self.assertEqual(sum(len(x) for x in assets.values()),36)
                    for items in assets.values():
                        for v in items.values():
                            ET.fromstring(z.read(v["editable_svg"]));raw=z.read(v["png"]);self.assertEqual(raw[:8],b"\x89PNG\r\n\x1a\n");self.assertEqual(list(struct.unpack(">II",raw[16:24])),v["pixels"])
                if m["opportunity"]=="OP-443":self.assertEqual(z.read("FieldContour.lv2/contour.so")[:4],b"\x7fELF")
        self.assertEqual(found,IDS)
    def test_packaged_material(self):
        self.assertIsNotNone(shutil.which("node"))
        with tempfile.TemporaryDirectory() as td:
            with zipfile.ZipFile(pkg("OP-299")) as z:z.extractall(td)
            p=pathlib.Path(td);page=(p/"standalone.html").read_text(encoding="utf-8");self.assertIn("function calculate",page);self.assertNotIn('src="app.js"',page)
            r=subprocess.run([sys.executable,str(p/"test_material.py"),"-v"],capture_output=True,text=True,timeout=60)
            self.assertEqual(r.returncode,0,r.stdout+r.stderr);self.assertIn("Ran 4 tests",r.stderr);self.assertNotIn("skipped",r.stderr)
    @unittest.skipUnless(platform.system()=="Linux" and platform.machine() in ("x86_64","AMD64"),"Exact bundled binary targets Linux x86-64")
    def test_packaged_lv2(self):
        self.assertIsNotNone(shutil.which("ffmpeg"))
        with tempfile.TemporaryDirectory() as td:
            with zipfile.ZipFile(pkg("OP-443")) as z:z.extractall(td)
            p=pathlib.Path(td)
            for bundle in (p/"FieldContour.lv2",p/"rebuilt/FieldContour.lv2"):
                if bundle.parent.name=="rebuilt":
                    subprocess.run([sys.executable,str(p/"source/build.py"),str(bundle.parent)],check=True,timeout=60,capture_output=True)
                r=subprocess.run([sys.executable,str(p/"source/test_plugin.py"),str(bundle)],capture_output=True,text=True,timeout=60)
                self.assertEqual(r.returncode,0,r.stdout+r.stderr)
                m=json.loads(r.stdout);self.assertEqual(m["native_ffmpeg_lv2_host"],"PASS");self.assertLess(m["max_native_sample_error"],3e-6)
if __name__=="__main__":unittest.main(verbosity=2)
