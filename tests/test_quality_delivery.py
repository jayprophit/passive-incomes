"""Reproduce quality scans and delivery editions; validate actual workbook cells and examples."""
import csv, hashlib, io, json, subprocess, sys, tempfile, unittest, zipfile
from decimal import Decimal
from pathlib import Path
from datetime import date
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
from build_quality_delivery import EXAMPLES,BUNDLES,read_registry,artifact
NS={"s":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
class ProductQualityTests(unittest.TestCase):
    def test_all_product_quality_records_and_freshness(self):
        audit=ROOT/"products/evidence/batch-006-quality-audit.json";index=ROOT/"registry/product-quality-register.csv"
        original=json.loads(audit.read_text())
        paths=[audit,index]+[ROOT/"products"/r["id"]/"README.md" for r in original["records"]]
        before={p:p.read_bytes() for p in paths}
        r=subprocess.run([sys.executable,str(ROOT/"scripts/build_product_quality.py")],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)
        self.assertEqual(before,{p:p.read_bytes() for p in paths})
        reg=read_registry()
        with index.open(newline="",encoding="utf-8") as f:rows={r["Item ID"]:r for r in csv.DictReader(f)}
        self.assertEqual(set(reg),set(rows));self.assertEqual(len(original["records"]),sum(r["Build status"]=="prototype" for r in reg.values()))
        for rec in original["records"]:
            oid=rec["id"];self.assertEqual(rec["sha256"],hashlib.sha256(artifact(reg[oid]).read_bytes()).hexdigest())
            guide=(ROOT/"products"/oid/"README.md").read_text()
            self.assertIn(rec["first_use"],guide);self.assertIn(rec["sha256"],guide)
            self.assertEqual(rows[oid]["Commercial acceptance"],"not established")
    def test_delivery_editions_preserve_exact_artifacts_licence_examples(self):
        path=ROOT/"products/evidence/batch-006-delivery-editions.json";doc=json.loads(path.read_text());rows=doc["editions"]
        paths=[path]+[ROOT/r["path"] for r in rows.values()];before={p:p.read_bytes() for p in paths}
        r=subprocess.run([sys.executable,str(ROOT/"scripts/build_quality_delivery.py")],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stdout+r.stderr);self.assertEqual(before,{p:p.read_bytes() for p in paths});self.assertEqual(len(rows),10)
        for oid,v in rows.items():
            original=(ROOT/v["original_artifact"]).read_bytes();self.assertEqual(hashlib.sha256(original).hexdigest(),v["original_sha256"])
            with zipfile.ZipFile(ROOT/v["path"]) as z:
                self.assertIsNone(z.testzip());self.assertEqual(z.read("LICENSE.txt"),(ROOT/"LICENSE").read_bytes())
                self.assertEqual(json.loads(z.read("examples.json")),{c:EXAMPLES[c] for c in BUNDLES.get(oid,[oid])})
                for member,c in v["components"].items():self.assertEqual(z.read(member),(ROOT/c["path"]).read_bytes())
    def test_synthetic_examples_target_actual_input_and_formula_cells(self):
        reg=read_registry()
        for oid,examples in EXAMPLES.items():
            with self.subTest(oid=oid),zipfile.ZipFile(artifact(reg[oid])) as z:
                book=ET.fromstring(z.read("xl/workbook.xml"));names=[s.get("name") for s in book.findall(".//s:sheet",NS)]
                for name,data in examples.items():
                    sheet=ET.fromstring(z.read(f"xl/worksheets/sheet{names.index(name)+1}.xml"))
                    cells={c.get("r"):c for c in sheet.findall(".//s:c",NS)}
                    for addr in data["inputs"]:
                        self.assertIn(addr,cells,(oid,name,addr));self.assertIsNone(cells[addr].find("s:f",NS),(oid,name,addr))
                    for addr in data["expected"]:
                        self.assertIn(addr,cells,(oid,name,addr));self.assertIsNotNone(cells[addr].find("s:f",NS),(oid,name,addr))
    def test_independent_example_arithmetic_and_statuses(self):
        ep=EXAMPLES
        t=ep["OP-001"]["Timesheet"];x=t["inputs"];e=t["expected"]
        def mins(v):h,m=map(int,v.split(":"));return h*60+m
        def gross(i):
            paid=Decimal((mins(x[f"E{i}"])-mins(x[f"D{i}"]))%1440-x[f"F{i}"])/60;standard=paid-Decimal(str(x[f"H{i}"]))
            return paid,standard,standard*Decimal(x[f"G{i}"])+Decimal(str(x[f"H{i}"]))*Decimal(x[f"I{i}"])
        for i in (10,11):
            self.assertEqual(tuple(Decimal(str(e[f"{c}{i}"])) for c in ("J","K","L")),gross(i))
        self.assertEqual(e["C5"],sum(gross(i)[2] for i in (10,11)));self.assertEqual(e["F5"],sum(gross(i)[0] for i in (10,11)))
        t=ep["OP-002"]["Cash ledger"];self.assertEqual(t["inputs"]["F10"]-t["inputs"]["F11"],t["expected"]["G5"])
        t=ep["OP-003"]["Invoice register"];x=t["inputs"];e=t["expected"]
        self.assertEqual(e["G5"],sum(x[f"F{i}"]-x[f"G{i}"] for i in (10,11)))
        self.assertLess(date.fromisoformat(x["E10"]),date.fromisoformat(x["C6"]));self.assertEqual(e["J10"],"Overdue");self.assertEqual(x["F11"],x["G11"]);self.assertEqual(e["J11"],"Paid")
        t=ep["OP-003"]["Invoice draft"];self.assertEqual(t["inputs"]["C10"]*t["inputs"]["D10"],t["expected"]["E10"])
        t=ep["OP-004"]["Forecast"];x=t["inputs"];e=t["expected"];self.assertEqual(x["C5"]+x["C10"]-x["D10"],e["H10"]);self.assertEqual(x["E10"]-x["F10"],e["J10"]);self.assertEqual(e["F5"],"")
        t=ep["OP-008"]["Job register"];x=t["inputs"];self.assertLessEqual((date.fromisoformat(x["H10"])-date.fromisoformat(x["C5"])).days,x["F5"]);self.assertEqual(t["expected"]["M10"],"Due soon")
        t=ep["OP-008"]["Action register"];self.assertEqual(t["inputs"]["C10"],ep["OP-008"]["Job register"]["inputs"]["B10"]);self.assertLess(date.fromisoformat(t["inputs"]["F10"]),date.fromisoformat(t["inputs"]["C5"]));self.assertEqual(t["expected"]["K10"],"Overdue")
        t=ep["OP-101"]["Mileage"];x=t["inputs"];e=t["expected"];self.assertEqual(e["F5"],x["H10"]-x["G10"]);self.assertEqual(Decimal(str(e["I5"])),Decimal(str(x["C5"]))*Decimal(e["F5"]))
        t=ep["OP-101"]["Vehicle costs"];x=t["inputs"];e=t["expected"];self.assertEqual(x["H10"]+x["H11"],e["C5"]);self.assertEqual(Decimal(x["H10"])/Decimal(x["G10"]),Decimal(str(e["I10"])))
        t=ep["OP-103"]["Training register"];self.assertLess(date.fromisoformat(t["inputs"]["H10"]),date.fromisoformat(t["inputs"]["C5"]));self.assertEqual(t["expected"]["L10"],"Overdue");self.assertEqual(t["inputs"]["I10"],"Not checked");self.assertEqual(t["expected"]["M10"],"Evidence to check")
        t=ep["OP-104"]["Asset register"];x=t["inputs"];e=t["expected"];self.assertEqual(e["I5"],x["H10"]);self.assertEqual(x["J11"],"Retired");self.assertEqual(e["M11"],"Closed")
