import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from db import AppDB
import db as dbmod
import restore
class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.db=AppDB(Path(self.tmp.name)/'test.db')
    def test_crud_and_summary(self):
        self.db.create_record('assumptions', {'name':'lifetime_inflation','value':'0.025','unit':'decimal'})
        self.db.create_record('assumptions', {'name':'max_reward_share','value':'0.35','unit':'decimal'})
        self.db.create_record('cost_stages', {'stage':'Adulthood','start_age':'25','end_age':'65','annual_cost':'12000','one_time_cost':'300000'})
        self.db.create_record('reward_rules', {'module':'e-learning','activity':'Course completion','basis':'completion','rate':'1','cap':'5'})
        self.db.create_record('ledger_events', {'event_type':'Revenue','module':'platform','amount':'50000'})
        self.db.create_record('ledger_events', {'event_type':'OperatingCost','module':'platform','amount':'12000'})
        self.db.create_record('ledger_events', {'event_type':'Reward','module':'e-learning','amount':'10000'})
        self.db.create_record('ledger_events', {'event_type':'Sink','module':'fees','amount':'1500'})
        self.db.create_record('ledger_events', {'event_type':'ConversionReserve','module':'reserve','amount':'1000'})
        self.db.create_record('risk_items', {'area':'token','risk':'Securities classification','severity':'Critical','status':'Open'})
        s=self.db.summary()
        self.assertEqual(s['cost_stages'],1); self.assertEqual(s['lifetime_cost_today'],780000.0); self.assertGreater(s['lifetime_cost_inflated_scenario'],780000.0)
        self.assertEqual(s['rewards_recorded'],10000.0); self.assertEqual(s['net_treasury_projection'],28500.0); self.assertEqual(s['reward_guardrail'],'WITHIN'); self.assertEqual(s['open_high_risks'],1); self.assertGreaterEqual(s['audit_events'],6)
        self.assertEqual(self.db.update_record('reward_rules',1, {'active':'No'})['active'],'No'); self.assertEqual(self.db.summary()['active_reward_rules'],0)
        self.assertTrue(self.db.delete_record('risk_items',1)); self.assertFalse(self.db.delete_record('risk_items',1))
    def test_validation_and_export(self):
        with self.assertRaises(ValueError): self.db.create_record('cost_stages', {})
        with self.assertRaises(ValueError): self.db.create_record('ledger_events', {'event_type':'Reward','module':'x','amount':'bad'})
        with self.assertRaises(ValueError): self.db.create_record('nope', {'x':1})
        self.assertEqual(set(self.db.export_all()), {'assumptions','cost_stages','reward_rules','ledger_events','risk_items','audit_events'})
    def test_export_restore_roundtrip(self):
        self.db.create_record('assumptions', {'name':'lifetime_inflation','value':'0.025'})
        self.db.create_record('cost_stages', {'stage':'Restore stage','start_age':'20','end_age':'30','annual_cost':'1000','one_time_cost':'500'})
        self.db.create_record('ledger_events', {'event_type':'Revenue','module':'platform','amount':'5000'})
        exported=self.db.export_all()
        newpath=Path(self.tmp.name)/'restored.db'
        AppDB(newpath)
        counts=restore.restore_export(exported, newpath, dbmod.TABLES)
        self.assertEqual(counts['cost_stages'],1); self.assertEqual(counts['ledger_events'],1); self.assertEqual(counts['audit_events'],3)
        restored=AppDB(newpath)
        self.assertEqual(restored.export_all()['cost_stages'][0]['stage'],'Restore stage')
        self.assertEqual(restored.summary()['lifetime_cost_today'],10500.0)
        self.assertEqual(restored.summary()['revenue_recorded'],5000.0)
        with self.assertRaises(ValueError): restore.restore_export({'unknown_table': []}, newpath, dbmod.TABLES)
        with self.assertRaises(ValueError): restore.restore_export({'cost_stages': [{'id':1,'bad_column':'x'}]}, newpath, dbmod.TABLES)
if __name__ == '__main__': unittest.main()
