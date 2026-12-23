import unittest,json
from copy import deepcopy
from fractions import Fraction as F
from src.statistics.sparse_spelling_rule_channel import SparseRuleDecoder
from src.statistics.resumable_sparse_rule_fit import continue_sparse_fit
class ResumeTests(unittest.TestCase):
    def decoder(self):return SparseRuleDecoder([('a',F(1,2)),('aa',F(1,2))],['x'],2,[('a','x')],F(1,1000))
    def data(self):return [('a',4),('x',3),('aa',2),('xx',1)]
    def prefix(self,n=3):return continue_sparse_fit(self.decoder(),self.data(),n)['trace']
    def test_uninterrupted_matches_qualified_fit(self):self.assertEqual(continue_sparse_fit(self.decoder(),self.data(),10),self.decoder().fit(self.data(),10))
    def test_json_roundtrip_resume_exact(self):self.assertEqual(continue_sparse_fit(self.decoder(),self.data(),10,json.loads(json.dumps(self.prefix()))),self.decoder().fit(self.data(),10))
    def test_multiple_checkpoints(self):
        p=self.prefix(2);p=continue_sparse_fit(self.decoder(),self.data(),5,p)['trace'];self.assertEqual(continue_sparse_fit(self.decoder(),self.data(),10,p),self.decoder().fit(self.data(),10))
    def test_completed_prefix_replay(self):self.assertEqual(continue_sparse_fit(self.decoder(),self.data(),3,self.prefix()),self.decoder().fit(self.data(),3))
    def test_mismatched_data_rejected(self):
        with self.assertRaises(ValueError):continue_sparse_fit(self.decoder(),[('a',1)],10,self.prefix())
    def test_nonconsecutive_prefix_rejected(self):
        p=self.prefix();p[1]['iteration']=4
        with self.assertRaises(ValueError):continue_sparse_fit(self.decoder(),self.data(),10,p)
    def test_invalid_total_budget(self):
        with self.assertRaises(ValueError):continue_sparse_fit(self.decoder(),self.data(),True)
    def test_prefix_past_target_rejected(self):
        with self.assertRaises(ValueError):continue_sparse_fit(self.decoder(),self.data(),2,self.prefix())
    def test_prefix_is_not_mutated(self):
        p=self.prefix();original=deepcopy(p);continue_sparse_fit(self.decoder(),self.data(),10,p);self.assertEqual(p,original)
    def test_checkpoint_interrupt_resumes_completed_iteration(self):
        saved=[]
        def hook(state):
            saved.append(deepcopy(state))
            if state['iterations_completed']==3:raise RuntimeError('simulated application stop')
        with self.assertRaises(RuntimeError):continue_sparse_fit(self.decoder(),self.data(),10,checkpoint=hook)
        self.assertEqual(saved[-1]['iterations_completed'],3);self.assertEqual(continue_sparse_fit(self.decoder(),self.data(),10,saved[-1]['trace']),self.decoder().fit(self.data(),10))
if __name__=='__main__':unittest.main()
