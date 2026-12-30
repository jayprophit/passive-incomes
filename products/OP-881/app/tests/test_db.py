import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from db import AppDB
class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.db=AppDB(Path(self.tmp.name)/'test.db')
    def test_crud_and_summary(self):
        pot=self.db.create_record('pots', {'title':'Community mapping project','pot_type':'R&D','target_amount':'1000','status':'Active'})
        self.db.create_record('pledges', {'pot_id':pot['id'],'amount':'250','source_type':'Mock voucher','status':'Recorded'})
        self.db.create_record('allocations', {'pot_id':pot['id'],'recipient':'Example charity','amount':'100','status':'Recorded'})
        c=self.db.create_record('contributions', {'pot_id':pot['id'],'contributor':'Alex','work_type':'Code','review_status':'Pending'})
        s=self.db.summary()
        self.assertEqual(s['pots'],1); self.assertEqual(s['pledges_recorded'],250.0); self.assertEqual(s['allocations_recorded'],100.0); self.assertEqual(s['unallocated_record'],150.0); self.assertEqual(s['pending_contributions'],1); self.assertGreaterEqual(s['audit_events'],3)
        self.assertEqual(self.db.update_record('contributions', c['id'], {'review_status':'Approved'}), self.db.get_record('contributions', c['id']))
        self.assertEqual(self.db.summary()['pending_contributions'],0)
        self.assertTrue(self.db.delete_record('pledges',1)); self.assertFalse(self.db.delete_record('pledges',1))
    def test_validation_and_export(self):
        with self.assertRaises(ValueError): self.db.create_record('pots', {})
        with self.assertRaises(ValueError): self.db.create_record('pledges', {'pot_id':1})
        with self.assertRaises(ValueError): self.db.create_record('nope', {'x':1})
        with self.assertRaises(ValueError): self.db.create_record('pledges', {'pot_id':1,'amount':'not-number'})
        self.db.create_record('proposals', {'title':'Fund test','proposer':'Alex'})
        self.assertEqual(set(self.db.export_all()), {'pots','pledges','contributions','allocations','proposals','audit_events'})
if __name__ == '__main__': unittest.main()
