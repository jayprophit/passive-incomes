"""Exact-package workflow rehearsals for the creator, prompt and CMS pilots."""
import csv
import hashlib
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]


class PilotWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.offers = {o["id"]: o for o in json.loads((ROOT/"commercial/offer-previews/offers.json").read_text())}

    def package(self, oid):
        offer = self.offers[oid]
        data = (ROOT/offer["artifact_path"]).read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), offer["sha256"])
        self.assertEqual(len(data), offer["bytes"])
        return zipfile.ZipFile(io.BytesIO(data))

    def test_prompt_work_instructions_distinct_shared_return_contract(self):
        # Static template/editorial check, not AI model execution or output validation.
        with self.package("OP-006") as z:
            names = sorted(n for n in z.namelist() if n.startswith("prompts/") and n.endswith(".md"))
            self.assertEqual(len(names), 12)
            tasks, contracts = set(), set()
            for n in names:
                template = z.read(n).decode().strip()
                before, tail = template.split("## Work\n", 1)
                work, response = tail.split("## Return\n", 1)
                tasks.add(work.strip())
                contracts.add(response.strip())
                for token in ("[project and revision]", "[requirements, files, observations]", "[permissions, budget, data handling, exclusions]"):
                    self.assertEqual(before.count(token), 1, n)
                self.assertIn("Verification", response)
            self.assertEqual(len(tasks), 12)
            # A common evidence/handoff contract is intentional, not generic filler.
            self.assertEqual(len(contracts), 1)

    def test_creator_stable_content_id_manual_workflow(self):
        examples = {
            "editorial-calendar.csv": {
                "Content_ID":"DEMO-01", "Working_title":"How to organise a test checklist",
                "Channel":"Example blog", "Audience":"New project maintainers",
                "Content_goal":"Explain a simple workflow", "Status":"Draft"},
            "asset-register.csv": {
                "Asset_ID":"DEMO-ASSET-01", "Content_ID":"DEMO-01", "Description":"Synthetic diagram",
                "Owner_or_source":"Original example", "Licence_or_permission":"Owner-created example",
                "Restrictions":"No real publication", "Evidence":"Synthetic only", "Review_status":"Draft"},
            "performance.csv": {
                "Content_ID":"DEMO-01", "Channel":"Example blog", "Period_start":"2026-12-01",
                "Period_end":"2026-12-07", "Impressions":"100", "Views":"20", "Clicks":"5",
                "Conversions":"1", "Attributed_revenue_GBP":"0", "Source":"Fictional fixture",
                "Notes":"No actual publication or customer data"},
        }
        output = {}
        with self.package("OP-768") as z:
            for name, record in examples.items():
                reader = csv.DictReader(io.StringIO(z.read(name).decode()))
                self.assertEqual(list(reader), [])
                self.assertTrue(set(record) <= set(reader.fieldnames))
                stream = io.StringIO()
                writer = csv.DictWriter(stream, fieldnames=reader.fieldnames)
                writer.writeheader()
                writer.writerow(record)
                roundtrip = list(csv.DictReader(io.StringIO(stream.getvalue())))
                self.assertEqual(len(roundtrip), 1)
                output[name] = roundtrip[0]
            known = {output["editorial-calendar.csv"]["Content_ID"]}
            self.assertTrue(all(row["Content_ID"] in known for row in output.values()))
            self.assertEqual(output["asset-register.csv"]["Asset_ID"], "DEMO-ASSET-01")
            self.assertEqual(output["performance.csv"]["Attributed_revenue_GBP"], "0")
            self.assertIn("Facts to verify", z.read("brief.md").decode())
            self.assertIn("Rights", z.read("publish-checklist.md").decode())
        # Joining rows here is a manual template workflow demonstration; the product has
        # no automated importer, validator, analytics or publication facility.

    def test_local_cms_actual_cli_and_source_preservation(self):
        with self.package("OP-784") as z, tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ("host.py","tidy_plugin.py"):
                (folder/name).write_bytes(z.read(name))
            source = folder/"input.txt"
            original = b"   Example  words  \n<script>alert(1)</script>  \n"
            source.write_bytes(original)
            def invoke(*args):
                return subprocess.run([sys.executable, "-E", "-s", str(folder/"host.py"), *map(str,args)],
                                      cwd=folder, capture_output=True, text=True, timeout=10)
            out = folder/"article.html"
            p = invoke(source,out,"--title","<Example>","--plugin","tidy")
            self.assertEqual(p.returncode,0,p.stderr)
            html = out.read_text()
            self.assertIn("&lt;Example&gt;",html)
            self.assertIn("Example words<br>&lt;script&gt;alert(1)&lt;/script&gt;",html)
            self.assertNotIn("<script>",html)
            self.assertEqual(source.read_bytes(),original)
            previous = out.read_bytes()
            p = invoke(source,out,"--plugin","unknown")
            self.assertNotEqual(p.returncode,0)
            self.assertEqual(out.read_bytes(),previous)
            p = invoke(source,source,"--plugin","tidy")
            self.assertNotEqual(p.returncode,0)
            self.assertIn("output cannot overwrite source",p.stderr)
            self.assertEqual(source.read_bytes(),original)
            plain = folder/"plain.html"
            p = invoke(source,plain)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertIn("Example  words",plain.read_text())
            self.assertEqual(source.read_bytes(),original)


if __name__=="__main__":
    unittest.main()
