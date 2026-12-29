import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from db import AppDB
class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.db = AppDB(Path(self.tmp.name) / 'test.db')
    def test_crud_and_summary(self):
        a = self.db.create_record('assets', {'symbol': 'BTC', 'name': 'Bitcoin', 'asset_type': 'Crypto', 'quantity': '0.5', 'cost_basis_fiat': '10000', 'manual_price_fiat': '30000'})
        self.db.create_record('transactions', {'asset_id': a['id'], 'date': '2026-12-29', 'tx_type': 'Buy', 'quantity': '0.5', 'price_fiat': '20000', 'fee_fiat': '25'})
        s = self.db.summary(); self.assertEqual(s['assets'], 1); self.assertEqual(s['transactions'], 1); self.assertEqual(s['total_cost_basis'], 10000.0); self.assertEqual(s['manual_market_value'], 15000.0); self.assertEqual(s['total_fees'], 25.0)
        self.assertEqual(self.db.update_record('assets', a['id'], {'quantity': '1'})['quantity'], 1.0)
        self.assertTrue(self.db.delete_record('transactions', 1)); self.assertFalse(self.db.delete_record('transactions', 1))
    def test_validation_and_export(self):
        with self.assertRaises(ValueError): self.db.create_record('assets', {})
        with self.assertRaises(ValueError): self.db.create_record('transactions', {'asset_id': 1})
        with self.assertRaises(ValueError): self.db.create_record('nope', {'x': 1})
        self.db.create_record('assets', {'symbol': 'GBP', 'asset_type': 'Fiat', 'quantity': '100', 'manual_price_fiat': '1'})
        self.assertEqual(set(self.db.export_all()), {'assets', 'transactions'})
if __name__ == '__main__': unittest.main()
