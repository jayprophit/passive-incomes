"""Structural quality screening tests; no semantic or market claims."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_product_quality import audit, screen_archive, signals, STAGES, validate_review


def make_zip(files):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as z:
        for name, value in files:
            z.writestr(name, value)
    return buffer.getvalue()


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


class ProductQualityTests(unittest.TestCase):
    def test_signal_not_a_fact_check(self):
        self.assertIn("generic_marketing", signals("A revolutionary game-changer"))
        self.assertIn("strong_claim_requires_evidence", signals("Guaranteed income"))
        self.assertIn("placeholder_or_unfinished", signals("TODO: review"))
        self.assertEqual(signals("A time and gross-pay tracker."), [])

    def test_archive_checks_code_and_text_without_executing(self):
        raw = make_zip([("README.md", "A revolutionary solution. TODO."),
                        ("tool.py", "def not_implemented():\n    pass\n"),
                        ("data.json", '{"ok":true}')])
        check = screen_archive(raw, ".zip")
        self.assertEqual(check["blockers"], [])
        self.assertEqual(check["text_files"], 3)
        self.assertEqual(check["source_code_files"], 1)
        self.assertTrue(any("possible_stub_or_unimplemented_function" in s["signals"] for s in check["signals"]))

    def test_unsafe_zip_and_bad_code_fail_closed(self):
        for files in [
            [("../outside.txt", "x")],
            [("C:/outside.txt", "x")],
            [("same.txt", "x"), ("SAME.txt", "y")],
            [("broken.py", "def broken(")],
            [("not-json.json", "{")],
        ]:
            with self.subTest(files=files):
                self.assertTrue(screen_archive(make_zip(files), ".zip")["blockers"])

    def fixture(self, root, stage="prototype"):
        # Five IDs intentionally share boilerplate; one artifact and two offers.
        cat = []
        reg = []
        asset = make_zip([("README.md", "Documented local sample"), ("tool.py", "def add(a,b):\n return a+b\n")])
        rel = "products/OP-001/OP-001_test.zip"
        (root / "products/OP-001").mkdir(parents=True)
        (root / rel).write_bytes(asset)
        (root / "products/OP-001/README.md").write_text("Local tool")
        (root / "products/evidence").mkdir()
        (root / "products/evidence/batch-test-manifest.json").write_text(
            json.dumps({"files": {rel: {"sha256": hashlib.sha256(asset).hexdigest(), "bytes": len(asset)}}}))
        for i in range(1, 6):
            oid = f"OP-{i:03d}"
            product = f"master/{oid}/README.md"
            (root / product).parent.mkdir(parents=True)
            (root / product).write_text(oid)
            state = stage if i == 1 else "idea"
            row = {"Opportunity ID or reference": oid, "Entry / product / service": f"Title {i}",
                   "Target customers": "Trial customers", "Origin / canonical owner": "Original",
                   "First revenue route": "Download", "Source entry ID": f"SRC-{i}",
                   "Original discussion / provenance": "Source", "Market opportunity / scope": "Shared description",
                   "Pros / advantages": "Shared pro", "Cons / risks": "Shared risk",
                   "Market validation action": "Test workflow", "Next action": "Validate",
                   "Release gate / requirements": "Qualify", "Market sizing input status": "Missing assumptions",
                   "Build status": state, "Product folder": product}
            cat.append(row)
            reg.append({"Item ID": oid, "Build status": state, "Artifact or app URL":
                        "https://github.com/jayprophit/passive-incomes/blob/main/" + rel if i == 1 else ""})
        write_csv(root / "data/passive-incomes-catalog.csv", cat)
        write_csv(root / "registry/built-products.csv", reg)
        write_csv(root / "commercial/offer-candidates.csv",
                  [{"offer_id": "OFFER-OP-001", "opportunity_ids": "OP-001", "offer_name": "Trial",
                    "proposed_paid_value": "Guidance", "required_next_evidence": "Test requirement"},
                   {"offer_id": "BUNDLE-TEST", "opportunity_ids": "OP-001;OP-002", "offer_name": "Bundle",
                    "proposed_paid_value": "Guidance", "required_next_evidence": "Test requirement"}])
        return rel

    def test_all_entries_screened_and_repeated_text_not_auto_deleted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.fixture(root)
            original = (root / "data/passive-incomes-catalog.csv").read_bytes()
            report = audit(root)
            self.assertEqual(report["summary"]["catalogue_entries_screened"], 5)
            self.assertEqual(report["summary"]["local_artifacts_screened"], 1)
            self.assertEqual(report["summary"]["commercial_offers_screened"], 2)
            self.assertEqual(report["summary"]["entries_with_shared_boilerplate"], 5)
            self.assertEqual(report["summary"]["structural_blockers"], 0)
            self.assertTrue(all(r["review_status"] == "screened_only" for r in report["products"]))
            self.assertEqual(original, (root / "data/passive-incomes-catalog.csv").read_bytes())

    def test_artifact_byte_tamper_is_blocker(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rel = self.fixture(root)
            (root / rel).write_bytes(b"tampered")
            report = audit(root)
            self.assertTrue(report["blockers"])
            self.assertEqual(report["products"][0]["review_status"], "screened_only")

    def test_built_or_released_cannot_bypass_quality_evidence(self):
        for stage in ("built", "released"):
            with self.subTest(stage=stage), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                rel = self.fixture(root, stage)
                self.assertIn("missing_quality_review_record", audit(root)["products"][0]["blockers"])
                (root / "quality/reviews").mkdir(parents=True)
                (root / "quality/reviews/OP-001.json").write_text(json.dumps({
                    "opportunity_id": "OP-001", "artifact_sha256": hashlib.sha256((root / rel).read_bytes()).hexdigest(),
                    "refined_by": "same", "verified_by": "same", "stages": {}
                }))
                self.assertIn("separate_reviewers_required", audit(root)["products"][0]["blockers"])

    def test_review_evidence_hash_binding(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "quality/reviews").mkdir(parents=True)
            record = root / "evidence.txt"
            record.write_text("synthetic evidence fixture; no actual review")
            expected = hashlib.sha256(record.read_bytes()).hexdigest()
            artifact = "a" * 64
            (root / "quality/reviews/OP-001.json").write_text(json.dumps({
                "opportunity_id": "OP-001", "artifact_sha256": artifact, "refined_by": "A",
                "verified_by": "B", "stages": {stage: {"status": "verified",
                    "evidence": [{"path": "evidence.txt", "sha256": expected}]} for stage in STAGES}
            }))
            self.assertEqual(validate_review(root, "OP-001", artifact, True), [])
            record.write_text("modified")
            self.assertTrue(validate_review(root, "OP-001", artifact, True))
            self.assertIn("review_artifact_mismatch", validate_review(root, "OP-001", "b" * 64, True))


if __name__ == "__main__":
    unittest.main()
