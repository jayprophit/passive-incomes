"""Regression checks for forward expansion and non-destructive regeneration."""
import csv
import hashlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "data/source/Commercial_Portfolio_All_Entries.csv"
REGISTRY = "registry/built-products.csv"
SCRIPT = "scripts/build_catalog.py"


class CatalogSafetyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for rel in (SOURCE, REGISTRY, SCRIPT):
            dest = self.root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, dest)
        shutil.copytree(ROOT / "data/extensions", self.root / "data/extensions")

    def run_generator(self, ok=True):
        result = subprocess.run([sys.executable, str(self.root / SCRIPT)],
                                cwd=self.root, capture_output=True, text=True)
        if ok:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def read_csv(self, rel):
        with (self.root / rel).open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            return list(reader.fieldnames), list(reader)

    def write_csv(self, rel, fields, rows):
        with (self.root / rel).open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)

    def test_assets_and_legacy_folders_survive_rebuild(self):
        self.run_generator()
        target = next((self.root / "master").rglob("op-001-*/README.md")).parent
        sentinel = target / "hand-authored-asset.bin"
        sentinel.write_bytes(b"preserve this build artifact")
        legacy = self.root / "catalog" / "original-notes.txt"
        legacy.parent.mkdir()
        legacy.write_text("preserve legacy provenance")
        product = self.root / "products" / "OP-001" / "download.xlsx"
        product.parent.mkdir(parents=True)
        product.write_bytes(b"preserve stable artifact")
        before = [hashlib.sha256(p.read_bytes()).hexdigest() for p in (sentinel, legacy, product)]
        self.run_generator()
        self.assertEqual(before, [hashlib.sha256(p.read_bytes()).hexdigest()
                                  for p in (sentinel, legacy, product)])

    def test_new_id_regeneration_preserves_registry_metadata(self):
        fields, rows = self.read_csv(SOURCE)
        all_rows = rows + [r for p in sorted((self.root / "data/extensions").glob("*.csv"))
                           for r in self.read_csv(str(p.relative_to(self.root)))[1]]
        primary = [r for r in all_rows if r["Record type"] == "Opportunity / component"]
        existing = {r["Opportunity ID or reference"] for r in primary}
        new_id = f"OP-{max(int(v.split('-')[1]) for v in existing) + 1:03}"
        new = dict(primary[0], **{"Opportunity ID or reference": new_id,
                   "Entry / product / service": "Temporary regression test opportunity",
                   "Order": str(max(int(r["Order"]) for r in all_rows) + 1),
                   "Source entry ID": "SRC-TEST"})
        source_before = (self.root / SOURCE).read_bytes()
        (self.root / "data/extensions").mkdir(exist_ok=True)
        self.write_csv("data/extensions/test-new.csv", fields, [new])
        registry_fields, old = self.read_csv(REGISTRY)
        old[0]["Notes"] = "preserve existing approved notes"
        self.write_csv(REGISTRY, registry_fields, old)
        self.run_generator()
        _, after = self.read_csv(REGISTRY)
        self.assertEqual(len(after), len(primary) + 1)
        self.assertEqual(after[0]["Notes"], "preserve existing approved notes")
        self.assertTrue(any(r["Item ID"] == new_id and r["Build status"] == "idea" for r in after))
        self.assertTrue(list((self.root / "master").rglob(new_id.lower() + "-*/README.md")))
        self.assertEqual(source_before, (self.root / SOURCE).read_bytes())
        _, queue = self.read_csv("registry/build-queue.csv")
        self.assertTrue(any(r["Item ID"] == new_id for r in queue))

    def test_extensions_reject_existing_order_and_bad_schema(self):
        fields, rows = self.read_csv(SOURCE)
        first = next(r for r in rows if r["Record type"] == "Opportunity / component")
        (self.root / "data/extensions").mkdir(exist_ok=True)
        extension = "data/extensions/test.csv"
        new = dict(first, **{"Opportunity ID or reference": "OP-9999", "Source entry ID": "SRC-TEST"})
        before = (self.root / REGISTRY).read_bytes()
        self.write_csv(extension, fields, [new])
        self.assertIn("Duplicate or invalid Order", self.run_generator(False).stderr)
        self.write_csv(extension, ["Record type"], [{"Record type": "Opportunity / component"}])
        self.assertIn("Extension schema mismatch", self.run_generator(False).stderr)
        self.assertEqual(before, (self.root / REGISTRY).read_bytes())

    def test_removal_and_duplicate_ids_fail_closed(self):
        fields, rows = self.read_csv(SOURCE)
        first = next(r for r in rows if r["Record type"] == "Opportunity / component")
        original_registry = (self.root / REGISTRY).read_bytes()
        self.write_csv(SOURCE, fields, rows + [first])
        self.assertIn("Duplicate opportunity IDs", self.run_generator(False).stderr)
        self.write_csv(SOURCE, fields, [r for r in rows if r is not first])
        self.assertIn("Source omits registered IDs", self.run_generator(False).stderr)
        self.assertEqual(original_registry, (self.root / REGISTRY).read_bytes())

    def test_renaming_requires_explicit_path_migration(self):
        self.run_generator()
        fields, rows = self.read_csv(SOURCE)
        first = next(r for r in rows if r["Record type"] == "Opportunity / component")
        first["Entry / product / service"] += " Changed"
        self.write_csv(SOURCE, fields, rows)
        self.assertIn("Catalogue path migration required", self.run_generator(False).stderr)
        self.assertTrue(list((self.root / "master").rglob("op-001-*/README.md")))


if __name__ == "__main__":
    unittest.main()
