"""Keep current trial instructions separate from historical price and readiness fields."""
import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import build_catalog as catalog


class PrototypeBriefs(unittest.TestCase):
    def test_guide_without_source_or_tracking_changes(self):
        fields, records = catalog.load_source()
        rows = {r["Opportunity ID or reference"]:r for r in records if r["Record type"]=="Opportunity / component"}
        briefs = catalog.load_prototype_briefs(set(rows))
        with catalog.REGISTRY.open(encoding="utf-8",newline="") as f:
            registry = {r["Item ID"]:r for r in csv.DictReader(f)}
        with (ROOT/"data/passive-incomes-catalog.csv").open(encoding="utf-8",newline="") as f:
            exported = {r["Opportunity ID or reference"]:r for r in csv.DictReader(f)}
        for i in range(212,217):
            key = f"OP-{i}"
            row, tracking = rows[key], registry[key]
            before = dict(row),dict(tracking)
            page = catalog.render_item(row,tracking,briefs[key])
            self.assertEqual(page,(ROOT/exported[key]["Product folder"]).read_text(encoding="utf-8"))
            self.assertEqual(before,(row,tracking))
            self.assertEqual({k:exported[key][k] for k in fields},row)
            if tracking["Build status"]=="prototype" and briefs[key]["Offer"]["status"]=="proposal_only":
                self.assertIn(briefs[key]["Trial"],page)
                self.assertIn(briefs[key]["Check"],page)
                self.assertIn(tracking["Artifact or app URL"],page)
                self.assertNotIn("Proposed expansion; not implemented",page)
                self.assertNotIn("Is this built?",page)
            for status in ("idea","released"):
                other = {**tracking,"Build status":status}
                self.assertEqual(catalog.render_item(row,other,briefs[key]),catalog.render_item(row,other))

    def test_reject_duplicate_unknown_empty_and_unrelated_briefs(self):
        fields = ["Item ID","Audience","Workflow","Limit","Trial","Check","Offer ID"]
        good = ["OP-212","Hosts","Measure","Bound","Try","Check","OFFER-OP-212"]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"briefs.csv"
            self.assertEqual(catalog.load_prototype_briefs(set(),path),{})
            for rows in [[good,good],[["OP-9999",*good[1:]]],[good[:-1]+["OFFER-OP-001"]],
                         [good[:1]+[""]+good[2:]],[good+["extra"]]]:
                with path.open("w",newline="",encoding="utf-8") as f:
                    csv.writer(f).writerows([fields,*rows])
                with self.assertRaises(SystemExit):
                    catalog.load_prototype_briefs({"OP-212"},path)
