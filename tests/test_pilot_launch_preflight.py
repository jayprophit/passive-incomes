"""Reject stale, incomplete or contradictory evidence without release claims."""
import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from pilot_launch_preflight import CALC, DELIVERY, MANIFEST, OFFERS, preflight, verify_native
from native_spreadsheet_qualification import load_editions


class PilotLaunchPreflightTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest, cls.workbooks, cls.editions = load_editions(ROOT)
        cls.native = json.loads((ROOT / CALC).read_bytes())

    def test_exact_recorded_evidence_and_manual_gates(self):
        report = preflight(ROOT)
        self.assertTrue(report["technical_evidence_consistent"])
        self.assertFalse(report["commercial_release_ready"])
        self.assertEqual(report["unique_recorded_cell_checks"], 140)
        self.assertEqual([p["opportunity_id"] for p in report["pilots"]],
                         ["OP-001", "OP-010", "OP-011"])
        for pilot in report["pilots"]:
            self.assertFalse(pilot["commercial_release_ready"])
            self.assertEqual(pilot["build_stage"], "prototype")
            self.assertEqual(len(pilot["remaining_gates"]), 5)

    def reject(self, mutate):
        report = copy.deepcopy(self.native)
        mutate(report)
        with self.assertRaises(ValueError):
            verify_native(report, self.manifest, self.workbooks, self.editions)

    def test_stale_or_incomplete_native_evidence_rejected(self):
        self.reject(lambda r: r.update(manifest_sha256="0" * 64))
        self.reject(lambda r: r["results"].pop())
        self.reject(lambda r: r["results"].append(r["results"][0]))
        self.reject(lambda r: r["results"][0]["checks"].pop())
        self.reject(lambda r: r["results"][0]["checks"].append(r["results"][0]["checks"][0]))
        self.reject(lambda r: r["summary"].update(passed=141))

    def test_false_pass_or_formula_error_rejected(self):
        self.reject(lambda r: r["results"][0]["checks"][0].update(actual=9999))
        self.reject(lambda r: r["results"][0]["checks"][0].update(formula_present=False))
        self.reject(lambda r: r["results"][0].update(formula_error_cells=["bad"]))
        self.reject(lambda r: r["results"][0].update(artifact_sha256="0" * 64))

    def fixture(self, directory):
        root = Path(directory)
        paths = {"LICENSE", MANIFEST, CALC, OFFERS, DELIVERY}
        manifest = json.loads((ROOT / MANIFEST).read_bytes())
        for edition in manifest["editions"].values():
            paths.update((edition["path"], edition["original_artifact"]))
            paths.update(component["path"] for component in edition["components"].values())
        for path in paths:
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, target)
        return root

    def test_tampered_delivery_receipt_or_offer_rejected(self):
        for path, mutate in (
            (DELIVERY, lambda d: d["tests"][0].update(delivery_sha256="0"*64)),
            (OFFERS, lambda d: d[0].update(checkout="live")),
            (OFFERS, lambda d: d[0].update(delivery_bytes=1)),
        ):
            with self.subTest(path=path), tempfile.TemporaryDirectory() as directory:
                root = self.fixture(directory)
                self.assertTrue(preflight(root)["technical_evidence_consistent"])
                data = json.loads((root / path).read_bytes())
                mutate(data)
                (root / path).write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    preflight(root)

    def test_tampered_packaged_bytes_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.fixture(directory)
            path = next((root / "products/OP-011/delivery").glob("*.zip"))
            path.write_bytes(path.read_bytes() + b"unexpected")
            with self.assertRaises(ValueError):
                preflight(root)


if __name__ == "__main__":
    unittest.main()
