import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from db import AppDB
class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.db = AppDB(Path(self.tmp.name) / 'test.db')
    def test_crud_and_summary(self):
        c = self.db.create_record('clients', {'name': 'Alex'})
        s = self.db.create_record('services', {'name': 'Consultation', 'duration_min': '60', 'price': '50'})
        self.db.create_record('bookings', {'client_id': c['id'], 'service_id': s['id'], 'date': '2099-01-01', 'status': 'Booked'})
        total = self.db.summary(); self.assertEqual(total['clients'], 1); self.assertEqual(total['services'], 1); self.assertEqual(total['bookings'], 1)
        self.assertEqual(total['bookings_upcoming'], 1); self.assertEqual(total['booked_value'], 50.0)
        self.assertEqual(self.db.update_record('clients', c['id'], {'phone': '123'})['phone'], '123')
        self.assertTrue(self.db.delete_record('services', s['id'])); self.assertFalse(self.db.delete_record('services', s['id']))
    def test_validation_and_export(self):
        with self.assertRaises(ValueError): self.db.create_record('clients', {})
        with self.assertRaises(ValueError): self.db.create_record('bookings', {'client_id': 1})
        with self.assertRaises(ValueError): self.db.create_record('nope', {'x': 1})
        self.db.create_record('clients', {'name': 'Jo'})
        self.assertEqual(set(self.db.export_all()), {'services', 'clients', 'bookings'})
if __name__ == '__main__': unittest.main()
