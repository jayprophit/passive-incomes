import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from db import AppDB
class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.db = AppDB(Path(self.tmp.name) / 'test.db')
    def test_crud_and_summary(self):
        o = self.db.create_record('opportunities', {'name': 'Timesheet kit', 'category': 'Business', 'cheapest_test': '10 outreach messages', 'test_cost': '20', 'test_hours': '3', 'validation_status': 'Testing'})
        self.db.create_record('evidence', {'opportunity_id': o['id'], 'date': '2026-12-29', 'evidence_type': 'Conversation', 'outcome': 'Interested, no payment yet'})
        s = self.db.summary(); self.assertEqual(s['opportunities'], 1); self.assertEqual(s['testing'], 1); self.assertEqual(s['total_test_cost'], 20.0); self.assertEqual(s['evidence_items'], 1)
        self.assertEqual(self.db.update_record('opportunities', o['id'], {'validation_status': 'Tested - buyer exists'})['validation_status'], 'Tested - buyer exists')
        self.assertTrue(self.db.delete_record('evidence', 1)); self.assertFalse(self.db.delete_record('evidence', 1))
    def test_validation_and_export(self):
        with self.assertRaises(ValueError): self.db.create_record('opportunities', {})
        with self.assertRaises(ValueError): self.db.create_record('evidence', {'opportunity_id': 1})
        with self.assertRaises(ValueError): self.db.create_record('nope', {'x': 1})
        self.db.create_record('opportunities', {'name': 'Test idea'})
        self.assertEqual(set(self.db.export_all()), {'opportunities', 'evidence'})
if __name__ == '__main__': unittest.main()
