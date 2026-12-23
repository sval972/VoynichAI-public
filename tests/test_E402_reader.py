import unittest
import torch
from tools.E402_reader import selected_indices,materialize_train,Reader,minimum_steps
from src.imaging.ctc_numpy import collapse
class FakeSelected:
    num_rows=1;column_names=['text','im']
    def to_pylist(self):return [dict(text='TRAIN_VALUE',im=dict(bytes=b'TRAIN_BYTES'))]
class FakeMixed:
    def take(self,indices):
        assert indices==[0];return FakeSelected()
    def to_pylist(self):raise AssertionError('Full protected table materialization forbidden')
class FakeFile:
    def read_row_group(self,i,columns):assert i==0 and columns==['text','im'];return FakeMixed()
class Tests(unittest.TestCase):
    def ledger(self):return [dict(row_index=0,role='TRAIN'),dict(row_index=1,role='VAL'),dict(row_index=2,role='FINAL')]
    def test_train_only_materialization(self):self.assertEqual(materialize_train(FakeFile(),self.ledger(),[0])[0]['text'],'TRAIN_VALUE')
    def test_protected(self):
        for i in [1,2]:
            with self.assertRaises(ValueError):selected_indices(self.ledger(),[i])
    def test_duplicate(self):
        with self.assertRaises(ValueError):selected_indices(self.ledger(),[0,0])
    def test_out_of_range(self):
        with self.assertRaises(ValueError):selected_indices(self.ledger(),[3])
    def test_exact_repeat_time(self):self.assertEqual(minimum_steps([1,1,2,2]),6);self.assertEqual(collapse([1,1,0,1,2,2]),[1,1,2])
    def test_model_length_and_gradient(self):
        torch.manual_seed(1);torch.set_num_threads(1);m=Reader(4);x=torch.ones(1,1,32,21,requires_grad=True);y=m(x);self.assertEqual(tuple(y.shape),(10,1,4));y.square().sum().backward();self.assertTrue(torch.isfinite(x.grad).all());self.assertGreater(float(x.grad.abs().sum()),0)
if __name__=='__main__':unittest.main()
