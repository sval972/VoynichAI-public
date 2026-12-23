import unittest
import numpy as np
from src.imaging.line_ctc_control import features,encode,decode,weight_loss_gradient,Adam,score_rows,ALPHABET
class LineControlTests(unittest.TestCase):
 def test_white_is_zero_ink(self):
  X,v=features(np.full((32,6),255,dtype=np.uint8),np.ones((32,6),bool));np.testing.assert_array_equal(X[:,:-1],0);np.testing.assert_array_equal(X[:,-1],1);self.assertEqual(X.shape,(3,41))
 def test_mask_exterior_white(self):
  X,v=features(np.zeros((32,6),dtype=np.uint8),np.zeros((32,6),bool));self.assertTrue(np.all(v==255));self.assertTrue(np.all(X[:,:-1]==0))
 def test_flip_context_bins(self):
  a=np.full((32,6),255,dtype=np.uint8);a[:4,4:]=0;X,v=features(a,np.ones_like(a,bool));self.assertTrue(np.all(v[:4,:2]==0));self.assertEqual(X[0,16],1);self.assertEqual(X[1,8],1);self.assertEqual(X[2,0],1)
 def test_odd_width_padding(self):
  X,v=features(np.zeros((32,5),dtype=np.uint8),np.ones((32,5),bool));self.assertEqual(X.shape,(3,41));self.assertTrue(np.all(X[2,16:24]==.5))
 def test_invalid_shapes_caps(self):
  with self.assertRaises(ValueError):features(np.zeros((32,4),dtype=np.uint8),np.zeros((32,3),bool))
  with self.assertRaises(ValueError):features(np.zeros((1,100),dtype=np.uint8),np.ones((1,100),bool))
 def test_alphabet_roundtrip(self):
  cp=[32,0x5d0,0x5ea,0xfb4f];self.assertEqual(decode(encode(cp)),cp);self.assertEqual(len(ALPHABET),30)
 def test_invalid_alphabet(self):
  with self.assertRaises(ValueError):encode([ord('z')])
 def test_weight_derivative(self):
  rng=np.random.default_rng(19);X=rng.normal(size=(4,3));W=rng.normal(size=(3,3));l,g=weight_loss_gradient(X,W,[1,2])
  for j in np.ndindex(W.shape):
   a=W.copy();b=W.copy();a[j]+=1e-5;b[j]-=1e-5;numeric=(weight_loss_gradient(X,a,[1,2])[0]-weight_loss_gradient(X,b,[1,2])[0])/(2e-5);self.assertAlmostEqual(g[j],numeric,places=7)
 def test_adam_first_step(self):
  W=np.zeros((2,2));g=np.array([[1,-2],[0,3.] ]);opt=Adam(W.shape);opt.update(W,g);np.testing.assert_allclose(W,-.03*g/(np.abs(g)+1e-8));self.assertEqual(opt.steps,1)
 def test_clip_before_moments(self):
  W=np.zeros((1,1));opt=Adam(W.shape);opt.update(W,np.array([[100.]]));self.assertAlmostEqual(opt.m[0,0],.5);self.assertAlmostEqual(opt.v[0,0],.025)
 def test_blank_ablation_keeps_bias(self):
  W=np.array([[0,9,0],[0,0,3.]]);rows=[dict(index=1,role='development',features=np.array([[1.,1],[1,1]]),target_labels=[2])];outputs,s=score_rows(rows,W,True);self.assertEqual(outputs[0]['predicted_codepoints'],decode([2]));self.assertEqual(s['edit_errors'],0)
 def test_insertions_can_exceed_one(self):
  W=np.eye(3)*10;rows=[dict(index=0,role='fit',features=np.array([[0,1,0],[0,0,1],[0,1,0],[0,0,1]]),target_labels=[1])];o,s=score_rows(rows,W);self.assertEqual(s['CER'],3)
if __name__=='__main__':unittest.main()
