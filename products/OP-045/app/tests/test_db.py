import sys, tempfile, unittest
from pathlib import Path
from datetime import date, timedelta

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from db import ContractorDB


class ContractorDBTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = ContractorDB(Path(self.tmp.name) / "test.db")

    def test_crud_and_summary(self):
        w = self.db.create_record("workers", {"name": "Alex", "role": "Supervisor", "active": "1"})
        soon = (date.today() + timedelta(days=10)).isoformat()
        expired = (date.today() - timedelta(days=5)).isoformat()
        self.db.create_record("training", {"worker_id": w["id"], "course": "First aid", "expires": soon})
        self.db.create_record("training", {"worker_id": w["id"], "course": "CSCS", "expires": expired})
        a = self.db.create_record("assets", {"name": "Excavator", "next_service": soon, "purchase_cost": "15000"})
        m = self.db.create_record("mileage", {"date": today(), "miles": "10", "rate": "0.45"})
        self.assertEqual(m["cost"], 4.5)
        self.db.create_record("site_diary", {"date": today(), "site": "Plot A", "signed_off": "0"})
        s = self.db.summary()
        self.assertEqual(s["workers"], 1)
        self.assertEqual(s["training_expiring_soon"], 1)
        self.assertEqual(s["training_expired"], 1)
        self.assertEqual(s["assets"], 1)
        self.assertEqual(s["assets_due_service"], 1)
        self.assertEqual(s["mileage_total_miles"], 10.0)
        self.assertEqual(s["mileage_total_cost"], 4.5)
        self.assertEqual(s["site_diary_unsigned"], 1)
        # update + delete
        upd = self.db.update_record("workers", w["id"], {"role": "Manager"})
        self.assertEqual(upd["role"], "Manager")
        self.assertTrue(self.db.delete_record("assets", a["id"]))
        self.assertFalse(self.db.delete_record("assets", a["id"]))

    def test_validation_and_export(self):
        with self.assertRaises(ValueError):
            self.db.create_record("workers", {})
        with self.assertRaises(ValueError):
            self.db.create_record("mileage", {"miles": "10"})
        with self.assertRaises(ValueError):
            self.db.create_record("unknown", {"x": 1})
        self.db.create_record("workers", {"name": "Jo"})
        export = self.db.export_all()
        self.assertEqual(set(export), {"workers", "training", "assets", "mileage", "site_diary"})
        self.assertEqual(len(export["workers"]), 1)


def today():
    return date.today().isoformat()


if __name__ == "__main__":
    unittest.main()
