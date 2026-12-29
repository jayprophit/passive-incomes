import sys, tempfile, unittest
from pathlib import Path
from datetime import date, timedelta

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from db import InvoiceDB


class InvoiceDBTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.db = InvoiceDB(Path(self.tmp.name) / "test.db")

    def test_invoice_status_and_summary(self):
        client = self.db.create_record("clients", {"name": "Acme Ltd", "email": "a@example.com"})
        overdue_due = (date.today() - timedelta(days=3)).isoformat()
        inv1 = self.db.create_record("invoices", {"invoice_no": "INV-001", "client_id": client["id"], "issue_date": date.today().isoformat(), "due_date": overdue_due, "amount": "500"})
        inv2 = self.db.create_record("invoices", {"invoice_no": "INV-002", "client_id": client["id"], "issue_date": date.today().isoformat(), "due_date": (date.today() + timedelta(days=7)).isoformat(), "amount": "200"})
        self.db.create_record("payments", {"invoice_id": inv2["id"], "date": date.today().isoformat(), "amount": "200", "method": "Bank transfer"})
        self.db.create_record("payments", {"invoice_id": inv1["id"], "date": date.today().isoformat(), "amount": "100"})
        inv = {r["id"]: r for r in self.db.invoices_enriched()}
        self.assertEqual(inv[inv1["id"]]["status"], "Overdue")
        self.assertEqual(inv[inv1["id"]]["outstanding"], 400.0)
        self.assertEqual(inv[inv2["id"]]["status"], "Paid")
        self.assertEqual(inv[inv2["id"]]["outstanding"], 0.0)
        s = self.db.summary()
        self.assertEqual(s["clients"], 1); self.assertEqual(s["invoices"], 2); self.assertEqual(s["payments"], 2)
        self.assertEqual(s["total_invoiced"], 700.0); self.assertEqual(s["total_paid"], 300.0)
        self.assertEqual(s["total_outstanding"], 400.0); self.assertEqual(s["invoices_overdue"], 1)
        self.assertEqual(s["invoices_outstanding"], 1)

    def test_update_delete_and_validation(self):
        c = self.db.create_record("clients", {"name": "Beta"})
        upd = self.db.update_record("clients", c["id"], {"phone": "123"})
        self.assertEqual(upd["phone"], "123")
        with self.assertRaises(ValueError): self.db.create_record("clients", {})
        with self.assertRaises(ValueError): self.db.create_record("invoices", {"invoice_no": "X"})
        with self.assertRaises(ValueError): self.db.create_record("nope", {"x": 1})
        self.assertTrue(self.db.delete_record("clients", c["id"]))
        self.assertFalse(self.db.delete_record("clients", c["id"]))
        self.assertEqual(set(self.db.export_all()), {"clients", "invoices", "payments"})


if __name__ == "__main__":
    unittest.main()
