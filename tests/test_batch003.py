"""Regression checks for the original Batch 003 packages and coverage index."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Batch003Tests(unittest.TestCase):
    def test_package_qualification(self):
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/verify_batch003.py')],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        verified = json.loads(result.stdout)
        recorded = json.loads((ROOT / 'products/evidence/batch-003-package-tests.json').read_text())
        self.assertEqual(verified['check_count'], recorded['check_count'])
        self.assertEqual(verified['checks'], recorded['checks'])

    def test_coverage_register_freshness(self):
        paths = [ROOT / 'registry/commercial-coverage.csv',
                 ROOT / 'docs/asset-and-online-business-coverage.md']
        before = [p.read_bytes() for p in paths]
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/build_coverage_register.py')],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(before, [p.read_bytes() for p in paths])


if __name__ == '__main__':
    unittest.main()
