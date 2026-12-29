"""Test fixture integrity and comparison without pretending to run Calc in CI."""
import io
import sys
from pathlib import Path
import unittest
import zipfile
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from native_spreadsheet_qualification import (archive, cells, digest, equal, fixture_bytes,
                                              inspect_result, load_editions, sheet_paths, tag, typed_input)


class NativeSpreadsheetHarnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest, cls.workbooks, cls.editions = load_editions(ROOT)

    def test_all_documented_editions_match_and_bundles_agree(self):
        self.assertEqual(len(self.editions), 10)
        self.assertEqual(len(self.workbooks), 8)
        self.assertEqual(sum(len(s["expected"]) for w in self.workbooks.values()
                             for s in w["examples"].values()), 77)

    def test_date_time_and_text_types(self):
        self.assertEqual(typed_input("2026-12-01"), ("n", "46357"))
        self.assertAlmostEqual(float(typed_input("08:00")[1]), 1 / 3)
        self.assertEqual(typed_input("DEMO-I1"), ("inlineStr", "DEMO-I1"))
        self.assertEqual(typed_input(0), ("n", "0"))
        for value in ("25:00", "12:70", "2026-02-30", True, float("inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                typed_input(value)

    def test_fixture_does_not_change_original_bytes_and_drops_formula_cache(self):
        w = self.workbooks["OP-001"]
        original = w["bytes"]
        built = fixture_bytes(original, w["examples"])
        self.assertEqual(digest(original), w["sha256"])
        self.assertNotEqual(original, built)
        with archive(original) as a, archive(built) as b:
            _, paths = sheet_paths(b)
            name = paths["Timesheet"]
            c = cells(ET.fromstring(b.read(name)))
            self.assertEqual(c["C10"].findtext(tag("is") + "/" + tag("t")), "DEMO-01")
            self.assertAlmostEqual(float(c["D10"].findtext(tag("v"))), 1 / 3)
            orig = cells(ET.fromstring(a.read(name)))
            self.assertEqual(orig["J10"].findtext(tag("f")), c["J10"].findtext(tag("f")))
            self.assertIsNone(c["C5"].find(tag("v")))
            self.assertEqual(a.read("xl/styles.xml"), b.read("xl/styles.xml"))

    def test_refuses_overwrite_of_formula_or_absent_input(self):
        original = self.workbooks["OP-001"]["bytes"]
        for cell in ("J10", "ZZ99"):
            with self.subTest(cell=cell), self.assertRaises(ValueError):
                fixture_bytes(original, {"Timesheet": {"inputs": {cell: 1}, "expected": {}}})

    def test_no_cached_output_is_not_pass(self):
        w = self.workbooks["OP-001"]
        checks, errors = inspect_result(fixture_bytes(w["bytes"], w["examples"]), w["examples"])
        self.assertTrue(any(c["result"] == "FAIL" for c in checks))
        self.assertFalse(errors)

    def test_typed_comparison_and_nonfinite(self):
        self.assertTrue(equal(8.500000001, 8.5))
        self.assertFalse(equal("8.5", 8.5))
        self.assertFalse(equal(False, 0))
        self.assertFalse(equal(None, ""))
        self.assertFalse(equal(float("inf"), 1))
        self.assertFalse(equal({"formula_error": "#VALUE!"}, ""))
        self.assertTrue(equal("", ""))


if __name__ == "__main__":
    unittest.main()
