"""Check data alignment, provenance and regeneration without editing the checkout."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
EK = Path("engineering-knowledge/universal")
sys.path.insert(0, str(ROOT / "scripts"))
from reconcile_universal_product_status import read, reconcile


class PortfolioSync(unittest.TestCase):
    def test_fields_and_permanent_id_links(self):
        active = read(ROOT / EK / "work-packages.csv")[1]
        archive = read(ROOT / EK / "completed-work-packages.csv")[1]
        entries = read(ROOT / EK / "product-opportunities.csv")[1]
        work = {r["opportunity_id"]: r for r in active + archive}
        self.assertEqual({r["opportunity_id"]: r["work_package_id"] for r in entries
                          if r["work_package_id"]},
                         {oid: r["work_package_id"] for oid, r in work.items()})
        self.assertEqual({r["opportunity_id"] for r in active},
                         {r["opportunity_id"] for r in entries if r["existing_build_status"] in ("idea", "spec")})
        for oid, r in work.items():
            self.assertEqual(r["target_repository"], "jayprophit/passive-incomes")
            self.assertEqual(r["target_files"], f"products/{oid}")
            self.assertIn("test", r["testing_requirements"].lower())
            self.assertIn("artifact", r["acceptance_criteria"].lower())
            self.assertIn("commercial release", r["authorisation_boundaries"])
            self.assertIn("checks pass", r["completion_conditions"])

    def test_invalid_width_rejected_before_rewriting(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "work-packages.csv"
            for row in ["id,repo", "id,repo,file,extra"]:
                path.write_text("id,repo,file\n" + row + "\n", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "width"):
                    read(path)

    def test_full_regeneration_and_reconciliation_match_checked_in_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            for folder in ("data", "engineering-knowledge"):
                shutil.copytree(ROOT / folder, d / folder)
            for rel in ("README.md", "registry/built-products.csv", "scripts/build_coverage.py",
                        "scripts/build_universal_engineering_architecture.py"):
                (d / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / rel, d / rel)
            tracked = [Path("README.md")] + [p.relative_to(ROOT) for p in (ROOT / "data").glob("build-coverage*")]
            tracked += [EK / x for x in ("work-packages.csv", "completed-work-packages.csv",
                        "source-registry.csv", "coverage-report.json", "README.md", "product-opportunities.csv")]
            for script in ("build_coverage.py", "build_universal_engineering_architecture.py"):
                result = subprocess.run([sys.executable, d / "scripts" / script], cwd=d,
                                        capture_output=True, text=True, timeout=60)
                self.assertEqual(result.returncode, 0, result.stderr)
            for phase in ("regeneration", "reconciliation"):
                if phase == "reconciliation":
                    reconcile(d)
                for rel in tracked:
                    self.assertTrue((d / rel).read_bytes() == (ROOT / rel).read_bytes(), f"{phase}: {rel}")

    def test_live_progress_refresh_preserves_release_history(self):
        import json
        knowledge = Path("engineering-knowledge")
        script = Path("scripts/build_engineering_knowledge.py")
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            shutil.copytree(ROOT / "data", d / "data")
            files = {script, EK / "coverage-report.json"}
            for name, field, digest in (("source-registry", "location", "content_sha256"),
                                        ("verification", "evidence_path", "sha256")):
                entries = read(ROOT / knowledge / "registries" / (name + ".csv"))[1]
                files.update(Path(r[field]) for r in entries if r[digest])
            for rel in files:
                (d / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / rel, d / rel)
            archive = d / knowledge / "checkpoints" / "2026-12-29-v3.0.0.json"
            archive.parent.mkdir()
            archive.write_bytes(b"saved release snapshot")

            def generate():
                return subprocess.run([sys.executable, d / script], cwd=d,
                                      capture_output=True, text=True, timeout=30)

            result = generate()
            self.assertEqual(result.returncode, 0, result.stderr)
            for rel in ("reports/progress.md", "registries/source-registry.csv", "registries/verification.csv"):
                self.assertEqual((d / knowledge / rel).read_bytes(), (ROOT / knowledge / rel).read_bytes(), rel)
            report = d / knowledge / "reports/progress.md"
            before = report.read_bytes()
            summary = d / "data/build-coverage-summary.json"
            coverage = json.loads(summary.read_bytes())
            coverage["prototype_count"] += 1
            summary.write_text(json.dumps(coverage), encoding="utf-8")
            result = generate()
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("reconcile universal product status", result.stderr)
            self.assertEqual(report.read_bytes(), before)
            self.assertEqual(archive.read_bytes(), b"saved release snapshot")
