import importlib, json, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from build_pilot_offers import offers,rehearse,OUT
class Batch005Tests(unittest.TestCase):
    def test_package_qualification(self):
        r=subprocess.run([sys.executable,str(ROOT/"scripts/verify_batch005.py")],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)
        actual=json.loads(r.stdout);record=json.loads((ROOT/"products/evidence/batch-005-package-tests.json").read_text())
        self.assertEqual(actual["check_count"],record["check_count"])
        self.assertEqual(actual["checks"],record["checks"])
    def test_expanded_scope_has_prototypes(self):
        import csv
        with (ROOT/"registry/built-products.csv").open(encoding="utf-8-sig",newline="") as f:rows={r["Item ID"]:r for r in csv.DictReader(f)}
        self.assertTrue(all(rows[f"OP-{i}"]["Build status"] in {"prototype","beta","built","released"} for i in range(743,796)))
    def test_pilot_preview_and_simulation_freshness(self):
        paths=[OUT/"offers.json",OUT/"index.html",OUT/"simulated-delivery-evidence.json"]
        before=[p.read_bytes() for p in paths]
        r=subprocess.run([sys.executable,str(ROOT/"scripts/build_pilot_offers.py")],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)
        self.assertEqual(before,[p.read_bytes() for p in paths])
        self.assertEqual(len(offers()),8)
        evidence=json.loads(paths[-1].read_text());self.assertEqual(len(evidence["tests"]),8)
        self.assertTrue(all(t["result"]=="PASS" and t["receipt"].startswith("SIMULATED-") for t in evidence["tests"]))
    def test_tampered_delivery_rejected(self):
        item=offers()[0]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"tampered.zip";data=bytearray((ROOT/item["delivery_path"]).read_bytes());data[-1]^=1;p.write_bytes(data)
            with self.assertRaisesRegex(ValueError,"hash"):rehearse(item,p)
    def test_preview_routes_licensed_editions(self):
        import hashlib, zipfile
        items=offers()
        revised=[x for x in items if x["delivery_edition"]=="0.2"]
        self.assertEqual({x["id"] for x in revised},{"OP-001","OP-010","OP-011"})
        for x in items:
            self.assertEqual(hashlib.sha256((ROOT/x["artifact_path"]).read_bytes()).hexdigest(),x["sha256"])
            self.assertEqual(hashlib.sha256((ROOT/x["delivery_path"]).read_bytes()).hexdigest(),x["delivery_sha256"])
            if x in revised:
                with zipfile.ZipFile(ROOT/x["delivery_path"]) as z:
                    self.assertEqual(z.read("LICENSE.txt"),(ROOT/"LICENSE").read_bytes())
                    self.assertIn("START_HERE.md",z.namelist())
            else:
                self.assertEqual(x["artifact_path"],x["delivery_path"])
