import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from verify_creative_batch012 import verify
class CreativeBatchTests(unittest.TestCase):
    def test_actual_pinned_assets_and_evidence(self):
        packages,members=verify(ROOT)
        self.assertEqual(packages,6)
        self.assertGreater(members,70)

    def test_permanent_work_package_ids_and_reconciled_coverage(self):
        import csv,json,subprocess
        ek=ROOT/"engineering-knowledge/universal"
        paths=[ek/n for n in ("product-opportunities.csv","work-packages.csv","completed-work-packages.csv","source-registry.csv","coverage-report.json","README.md")]
        before={p:p.read_bytes() for p in paths}
        result=subprocess.run([sys.executable,str(ROOT/"scripts/reconcile_universal_product_status.py")],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertEqual(before,{p:p.read_bytes() for p in paths})
        def read(p):
            with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
        archived=read(paths[2]);active=read(paths[1]);ops={r["opportunity_id"]:r for r in read(paths[0])}
        self.assertEqual(len({r["work_package_id"] for r in active+archived}),len(active)+len(archived))
        known={"OP-244":"WPK-U-0076","OP-272":"WPK-U-0102","OP-448":"WPK-U-0348","OP-453":"WPK-U-0353"}
        for oid,wpk in known.items():
            self.assertTrue(any(r["opportunity_id"]==oid and r["work_package_id"]==wpk for r in archived))
            self.assertEqual(ops[oid]["work_package_id"],wpk)
            self.assertEqual(ops[oid]["existing_build_status"],"prototype")
        report=json.loads(paths[4].read_text())
        self.assertEqual(report["unbuilt_work_packages"],len(active))
        self.assertEqual(report["existing_prototypes"],sum(r["existing_build_status"]=="prototype" for r in ops.values()))
