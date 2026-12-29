"""Verify every ID is tracked and unsupported/untested targets cannot be called complete."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from build_platform_stack_register import build,write_csv,validate_record,SPEC_PATH,REG_PATH,read_table,SOURCE_PATH


class PlatformStackTests(unittest.TestCase):
    def test_every_repository_id_has_planning_route_and_multiple_choices(self):
        rows, blockers=build(ROOT)
        spec=json.loads((ROOT/SPEC_PATH).read_text())
        self.assertFalse(blockers)
        self.assertEqual({r["opportunity_id"] for r in rows},set(read_table(ROOT,SOURCE_PATH)))
        self.assertGreaterEqual(len(spec["targets"]),20)
        self.assertGreaterEqual(len(spec["profiles"]),20)
        for r in rows:
            choices=spec["profiles"][r["delivery_profile"]]
            self.assertGreaterEqual(len(choices["formats"]),3)
            self.assertGreaterEqual(len(choices["architectures"]),2)
            if r["build_stage"] in {"idea","spec","prototype"}:
                self.assertNotEqual(r["platform_coverage"],"evidence_structure_checked")
        self.assertEqual(write_csv(rows),(ROOT/REG_PATH).read_text())

    def test_release_record_requires_target_and_stack_evidence(self):
        spec=json.loads((ROOT/SPEC_PATH).read_text())
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            ev=root/"trace.txt"
            ev.write_text("Synthetic test fixture only; not genuine qualification.")
            e={"path":"trace.txt","sha256":hashlib.sha256(ev.read_bytes()).hexdigest()}
            profile="spreadsheet"
            oid="OP-001"
            registry={"Repository URL":"https://example.invalid/repository","Artifact or app URL":""}
            quality={"Artifact SHA256":"a"*64}
            verified={"status":"verified","environment":"Synthetic runner","workflow":"fixture workflow","result":"fixture result","evidence":[e]}
            model={"opportunity_id":oid,"profile":profile,"artifact_sha256":"a"*64,"scope":"fixture","reviewer":"fixture",
                   "targets":{t:deepcopy(verified) for t in spec["targets"]},
                   "delivery_options":[{"format":"XLSX","status":"verified","evidence":[e]},{"format":"ODS","status":"verified","evidence":[e]}],
                   "layers":{l:{"status":"verified","evidence":[e]} for l in spec["core_layers"]+spec["additional_layers"]}}
            validate_record(root,oid,profile,spec,registry,quality,model)
            for change in [
                lambda r:r["targets"].pop("ipados"),
                lambda r:r["targets"]["ipados"].update(status="untested"),
                lambda r:r["targets"]["ipados"].update(status="unsupported",reason="fixture"),
                lambda r:r["layers"]["functional_validation"].update(status="not_applicable",reason="fixture"),
                lambda r:r["delivery_options"].pop(),
                lambda r:r.update(artifact_sha256="b"*64),
            ]:
                bad=deepcopy(model);change(bad)
                with self.assertRaises(ValueError):
                    validate_record(root,oid,profile,spec,registry,quality,bad)
            ev.write_text("Evidence changed")
            with self.assertRaises(ValueError):
                validate_record(root,oid,profile,spec,registry,quality,model)

    def test_required_application_stack_cannot_be_relabelled_not_applicable(self):
        spec=json.loads((ROOT/SPEC_PATH).read_text())
        self.assertIn("frontend",spec["profiles"]["web_app"]["required_layers"])
        self.assertIn("backend_services",spec["profiles"]["web_app"]["required_layers"])
        self.assertIn("persistent_storage",spec["profiles"]["platform_infrastructure"]["required_layers"])
        self.assertIn("hardware_manufacturing",spec["profiles"]["cad_manufacturing"]["required_layers"])
        self.assertNotIn("backend_services",spec["profiles"]["document_template"]["required_layers"])


if __name__=="__main__":
    unittest.main()
