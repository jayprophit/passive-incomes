"""Qualification-kit tests verify real seeded OOXML, not native-app acceptance."""
import csv
import io
import json
import sys
import unittest
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_device_qualification_kit import KIT, build, verify
from native_spreadsheet_qualification import (
    archive, cells, digest, load_editions, sheet_paths, tag, typed_input,
)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
        self.tags = []

    def handle_starttag(self, tag_name, attrs):
        self.tags.append(tag_name)
        self.hrefs.extend(value for name, value in attrs if name == "href")


class DeviceQualificationKitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest_sha, cls.workbooks, cls.editions = load_editions(ROOT)
        cls.raw = (ROOT / KIT).read_bytes()
        cls.manifest = verify(ROOT, cls.raw)

    def test_committed_kit_binds_all_unique_workbooks_and_140_expected_cells(self):
        self.assertEqual(self.manifest["source_delivery_manifest_sha256"], self.manifest_sha)
        self.assertEqual(self.manifest["source_editions"], self.editions)
        self.assertEqual(self.manifest["fixture_count"], 16)
        self.assertEqual(self.manifest["expected_cell_checks"], 140)
        self.assertFalse(self.manifest["independent_acceptance"])
        self.assertFalse(self.manifest["commercial_release_ready"])
        self.assertEqual(self.manifest["test_status"], "NOT TESTED ON TARGET DEVICE")
        keyed = {(row["opportunity_id"], row["scenario"]) for row in self.manifest["fixtures"]}
        self.assertEqual(keyed, {(oid, scenario) for oid in self.workbooks
                                 for scenario in ("documented-example", "adverse-boundary")})
        with archive(self.raw) as package:
            self.assertEqual(package.read("LICENSE.txt"), (ROOT / "LICENSE").read_bytes())
            self.assertEqual(json.loads(package.read("manifest.json")), self.manifest)

    def test_every_fixture_preserves_formulas_and_other_members_and_seeds_inputs(self):
        with archive(self.raw) as package:
            for record in self.manifest["fixtures"]:
                name, oid = record["fixture_path"], record["opportunity_id"]
                with self.subTest(name=name):
                    raw = package.read(name)
                    self.assertEqual(digest(raw), record["fixture_sha256"])
                    self.assertEqual(len(raw), record["fixture_bytes"])
                    original = self.workbooks[oid]["bytes"]
                    self.assertEqual(digest(original), record["source_workbook_sha256"])
                    with archive(original) as before, archive(raw) as after:
                        book, paths = sheet_paths(after)
                        _, original_paths = sheet_paths(before)
                        self.assertEqual(paths, original_paths)
                        self.assertEqual(set(after.namelist()), set(before.namelist()))
                        calc = book.find(tag("calcPr"))
                        self.assertEqual(calc.get("calcMode"), "auto")
                        self.assertEqual(calc.get("fullCalcOnLoad"), "1")
                        self.assertEqual(calc.get("forceFullCalc"), "1")
                        mutable = {"xl/workbook.xml", *paths.values()}
                        for member in set(before.namelist()) - mutable:
                            self.assertEqual(before.read(member), after.read(member))
                        for sheet, path in paths.items():
                            a = cells(ET.fromstring(before.read(path)))
                            b = cells(ET.fromstring(after.read(path)))
                            self.assertEqual(set(a), set(b))
                            source_formulas = {k: c.findtext(tag("f")) for k, c in a.items()
                                               if c.find(tag("f")) is not None}
                            seeded_formulas = {k: c.findtext(tag("f")) for k, c in b.items()
                                               if c.find(tag("f")) is not None}
                            self.assertEqual(source_formulas, seeded_formulas)
                            for cell in seeded_formulas:
                                self.assertIsNone(b[cell].find(tag("v")))
                                self.assertIsNone(b[cell].find(tag("is")))
                            for cell, value in record["expected"].get(sheet, {}).get("inputs", {}).items():
                                if value is None:
                                    self.assertFalse(list(b[cell]))
                                else:
                                    kind, encoded = typed_input(value)
                                    self.assertEqual(b[cell].get("t"), kind)
                                    actual = (b[cell].findtext(tag("v")) if kind == "n" else
                                              b[cell].findtext(tag("is") + "/" + tag("t")))
                                    self.assertEqual(actual, encoded)

    def test_manual_csv_and_local_html_have_no_precompleted_observations(self):
        with archive(self.raw) as package:
            rows = list(csv.DictReader(io.StringIO(package.read("observations.csv").decode("utf-8-sig"))))
            self.assertEqual(len(rows), 140)
            keys = {(r["Fixture"], r["Worksheet"], r["Cell"]) for r in rows}
            self.assertEqual(len(keys), 140)
            for row in rows:
                self.assertEqual(row["PASS/FAIL/NOT TESTED"], "NOT TESTED")
                self.assertEqual(row["Observed value"], "")
                self.assertEqual(row["Formula present?"], "")
                self.assertEqual(row["Evidence reference / notes"], "")
                self.assertIn(row["Fixture"], package.namelist())
            parser = Links()
            parser.feed(package.read("START_HERE.html").decode("utf-8"))
            self.assertEqual(set(parser.hrefs), {"observations.csv", *[r["fixture_path"] for r in self.manifest["fixtures"]]})
            self.assertNotIn("script", parser.tags)
            self.assertNotIn("form", parser.tags)

    def test_rebuild_preserves_source_bytes_and_verifies(self):
        raw, manifest = build(ROOT)
        self.assertEqual(verify(ROOT, raw), manifest)
        before_hashes = {row["opportunity_id"]: row["sha256"] for row in self.editions}
        _, _, after = load_editions(ROOT)
        self.assertEqual(before_hashes, {row["opportunity_id"]: row["sha256"] for row in after})
        # Inner ZIP representation may differ on other Python/zlib versions;
        # verify actual member contents and hashes rather than relying on bytes.

    def mutation(self, mutate):
        with archive(self.raw) as package:
            content = {n: package.read(n) for n in package.namelist()}
        mutate(content)
        result = io.BytesIO()
        with zipfile.ZipFile(result, "w") as package:
            for name, value in content.items():
                package.writestr(name, value)
        return result.getvalue()

    def test_reject_missing_forged_or_different_fixture_and_claims(self):
        name = self.manifest["fixtures"][0]["fixture_path"]
        oid = self.manifest["fixtures"][0]["opportunity_id"]
        def mark_pass(content):
            doc = json.loads(content["manifest.json"])
            doc["commercial_release_ready"] = True
            content["manifest.json"] = json.dumps(doc).encode()
        mutations = (
            lambda c: c.pop(name),
            lambda c: c.update({name: self.workbooks[oid]["bytes"]}),
            lambda c: c.update({"observations.csv": b"PASS"}),
            mark_pass,
        )
        for mutate in mutations:
            with self.subTest(mutate=mutate), self.assertRaises(ValueError):
                verify(ROOT, self.mutation(mutate))


if __name__ == "__main__":
    unittest.main()
