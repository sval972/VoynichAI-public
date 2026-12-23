import unittest
from tools.E402_selection_v2 import selected_indices,materialize_train
class Selected:
    num_rows=1;column_names=['text','im']
    def to_pylist(self):return [{'text':'ONLY_TRAIN','im':{'bytes':b'ONLY_TRAIN'}}]
class Mixed:
    def take(self,i):assert i==[0];return Selected()
    def to_pylist(self):raise AssertionError('Protected materialization')
class File:
    def read_row_group(self,g,columns):assert g==0 and columns==['text','im'];return Mixed()
class Tests(unittest.TestCase):
    def ledger(self):return [dict(row_index=0,role='TRAIN'),dict(row_index=1,role='VAL')]
    def test_selected_only(self):self.assertEqual(materialize_train(File(),self.ledger(),[0])[0]['text'],'ONLY_TRAIN')
    def test_protected_closed(self):
        with self.assertRaises(ValueError):materialize_train(File(),self.ledger(),[1])
    def test_duplicate_closed(self):
        with self.assertRaises(ValueError):selected_indices(self.ledger(),[0,0])
if __name__=='__main__':unittest.main()
