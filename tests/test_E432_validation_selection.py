import unittest
from tools.E432_validation_selection import selected_validation,materialize_validation
class Fixtures(unittest.TestCase):
    def ledger(self):return [dict(row_index=i,role=r) for i,r in enumerate(['FINAL','VAL','TRAIN','VAL'])]
    def test_full(self):self.assertEqual(selected_validation(self.ledger(),[1,3]),[1,3])
    def test_final_rejected(self):
        with self.assertRaises(ValueError):selected_validation(self.ledger(),[0,1,3])
    def test_subset_rejected(self):
        with self.assertRaises(ValueError):selected_validation(self.ledger(),[1])
    def test_order_rejected(self):
        with self.assertRaises(ValueError):selected_validation(self.ledger(),[3,1])
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):selected_validation(self.ledger(),[1,1,3])
    def test_selection_before_materialization(self):
        events=[]
        class Selected:
            num_rows=2;column_names=['text','im']
            def to_pylist(self):events.append('selected_values');return ['one','three']
        class Mixed:
            def take(self,indices):events.append(('take',indices));return Selected()
            def to_pylist(self):raise AssertionError('Mixed protected group exposed')
        class File:
            def read_row_group(self,group,columns):events.append(('read',group,columns));return Mixed()
        self.assertEqual(materialize_validation(File(),self.ledger(),[1,3]),['one','three']);self.assertEqual(events,[('read',0,['text','im']),('take',[1,3]),'selected_values'])
if __name__=='__main__':unittest.main()
