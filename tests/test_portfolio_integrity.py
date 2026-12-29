"""Verify that the integrity guard rejects a mutated source and artifact."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class IntegrityTests(unittest.TestCase):
    def check(self, root, message=None):
        p = subprocess.run([sys.executable, str(root/"scripts/verify_portfolio.py")],
                           text=True, capture_output=True, cwd=root)
        if message is None:
            self.assertEqual(p.returncode, 0, p.stdout+p.stderr)
        else:
            self.assertNotEqual(p.returncode, 0)
            self.assertIn(message, p.stderr+p.stdout)

    def test_current_portfolio_integrity(self):
        self.check(ROOT)

    def test_modified_source_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for folder in ("scripts", "data/source"):
                shutil.copytree(ROOT/folder, root/folder, ignore=shutil.ignore_patterns("__pycache__"))
            with (root/"data/source/Commercial_Portfolio_All_Entries.csv").open("ab") as f:
                f.write(b"tamper")
            self.check(root, "Original source snapshot changed")

    def test_modified_artifact_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for folder in ("scripts", "data", "master", "registry", "products"):
                shutil.copytree(ROOT/folder, root/folder, ignore=shutil.ignore_patterns("__pycache__"))
            target = next((root/"products/OP-101").glob("*.xlsx"))
            with target.open("ab") as f:
                f.write(b"tamper")
            self.check(root, "Artifact hash/size mismatch")

if __name__ == "__main__":
    unittest.main()
