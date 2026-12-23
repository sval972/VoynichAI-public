import unittest
from tools.E401_source_roles import allocate
class Tests(unittest.TestCase):
    def rows(self,x):return allocate(x,'a'*64,'fixed.parquet')
    def test_train(self):self.assertEqual(self.rows([dict(shelfmark='X',gen_split='train')])[0]['role'],'TRAIN')
    def test_aliases_preserved(self):
        z=self.rows([dict(shelfmark='X',gen_split=s) for s in ['val','dev','validation','test']]);self.assertEqual([x['role'] for x in z],['VAL','VAL','VAL','FINAL']);self.assertEqual([x['raw_gen_split'] for x in z],['val','dev','validation','test'])
    def test_unknown_closed(self):self.assertEqual(self.rows([dict(shelfmark='X',gen_split='other')])[0]['role'],'PROTECTED_UNKNOWN')
    def test_case_not_folded(self):self.assertEqual(self.rows([dict(shelfmark='X',gen_split='Train')])[0]['role'],'PROTECTED_UNKNOWN')
    def test_null_closed(self):self.assertEqual(self.rows([dict(shelfmark='X',gen_split=None)])[0]['role'],'PROTECTED_UNKNOWN')
    def test_blank_group_closed(self):self.assertEqual(self.rows([dict(shelfmark=' ',gen_split='train')])[0]['role'],'PROTECTED_UNKNOWN')
    def test_duplicate_metadata_positions_retained(self):
        x=dict(shelfmark=' X ',gen_split='train');z=self.rows([x,x]);self.assertNotEqual(z[0]['id'],z[1]['id']);self.assertEqual(z[0]['raw_shelfmark'],' X ');self.assertEqual(len(z),2)
if __name__=='__main__':unittest.main()
