import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from db import AppDB
class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.db = AppDB(Path(self.tmp.name) / 'test.db')
    def test_crud_and_summary(self):
        s = self.db.create_record('staff', {'name': 'Sam', 'role': 'Engineer'})
        self.db.create_record('claims', {'staff_id': s['id'], 'date': '2026-12-29', 'category': 'Travel', 'amount': '42.50', 'status': 'Submitted'})
        self.db.create_record('claims', {'staff_id': s['id'], 'date': '2026-12-29', 'category': 'Equipment', 'amount': '100', 'status': 'Approved'})
        total = self.db.summary(); self.assertEqual(total['staff'], 1); self.assertEqual(total['claims'], 2)
        self.assertEqual(total['total_claimed'], 142.5); self.assertEqual(total['submitted'], 1); self.assertEqual(total['approved_total'], 100.0)
        self.assertEqual(self.db.update_record('staff', s['id'], {'team': 'Ops'})['team'], 'Ops')
        self.assertTrue(self.db.delete_record('claims', 1)); self.assertFalse(self.db.delete_record('claims', 1))
    def test_validation_and_export(self):
        with self.assertRaises(ValueError): self.db.create_record('staff', {})
        with self.assertRaises(ValueError): self.db.create_record('claims', {'staff_id': 1})
        with self.assertRaises(ValueError): self.db.create_record('nope', {'x': 1})
        self.db.create_record('staff', {'name': 'Jo'})
        self.assertEqual(set(self.db.export_all()), {'staff', 'claims'})
if __name__ == '__main__': unittest.main()
