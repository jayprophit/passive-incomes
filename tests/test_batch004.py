import json, subprocess, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class Batch004Tests(unittest.TestCase):
    def test_package_qualification(self):
        r=subprocess.run([sys.executable,str(ROOT/"scripts/verify_batch004.py")],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)
        actual=json.loads(r.stdout);record=json.loads((ROOT/"products/evidence/batch-004-package-tests.json").read_text())
        self.assertEqual(actual["check_count"],record["check_count"])
        self.assertEqual(actual["checks"],record["checks"])
