import unittest
import numpy as np
from src.imaging.recurrent_reader32 import score_recurrent32
from src.imaging.bidirectional_ctc32 import initialize_bidirectional32,forward_bidirectional32
from src.imaging.export_ctc32 import encode32
from tools.source2_verification_helpers import graph_probability

class RecurrentReaderTests(unittest.TestCase):
 def example(self):
  X=np.random.default_rng(17701).normal(0,.2,(4,3));X[:,-1]=1;return dict(index='generated',role='fixture',features=X,target_labels=[30,31]),initialize_bidirectional32(3,2,17702)
 def test_selected_and_reference_graphs(self):
  row,P=self.example();logits=forward_bidirectional32(row['features'],P)[0]
  for mode in ('greedy','beam32'):
   z=score_recurrent32(row,P,mode);pred=encode32(z['predicted_codepoints']);self.assertAlmostEqual(z['reference_CTC_loss'],-graph_probability(logits,row['target_labels']),places=12);self.assertAlmostEqual(z['exact_selected_log_probability'],graph_probability(logits,pred),places=12)
 def test_empty_reference_and_blank_bias(self):
  row,P=self.example();row['target_labels']=[];P={k:np.zeros_like(v) for k,v in P.items()};P['Wo'][-1,0]=10
  for mode in ('greedy','beam32'):self.assertEqual(score_recurrent32(row,P,mode)['predicted_codepoints'],[])
 def test_all_class_codepoints_are_preserved(self):
  row,P=self.example();row['features']=row['features'][:1];row['target_labels']=[31];P={k:np.zeros_like(v) for k,v in P.items()};P['Wo'][-1,31]=10;self.assertEqual(score_recurrent32(row,P,'beam32')['predicted_codepoints'],[58])
 def test_invalid_decoder_is_rejected(self):
  row,P=self.example()
  with self.assertRaises(ValueError):score_recurrent32(row,P,'unregistered')
 def test_no_mutation(self):
  row,P=self.example();X=row['features'].copy();target=row['target_labels'].copy();before={k:v.copy() for k,v in P.items()};score_recurrent32(row,P,'beam32');np.testing.assert_array_equal(X,row['features']);self.assertEqual(target,row['target_labels'])
  for k in P:np.testing.assert_array_equal(P[k],before[k])

if __name__=='__main__':unittest.main()
