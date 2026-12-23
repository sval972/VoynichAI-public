import unittest,math,tempfile
from pathlib import Path
import numpy as np
from src.imaging.export_ctc32 import initialize32,forward32,loss_gradient32,objective32,encode32,decode32,score32,JointAdam
from src.imaging.export_prefix_beam32 import prefix_beam_export32
from src.imaging.ctc_prefix_beam import prefix_beam
from src.imaging.nonlinear_ctc import forward
from src.imaging.native_checkpoint_io import native_verified_npz
from tests.test_ctc_numpy import brute
from tests.test_ctc_prefix_beam import exact_distribution
class ExportCTC32Tests(unittest.TestCase):
 def test_full32_exhaustive_loss_gradient(self):
  a=np.random.default_rng(171).normal(0,.7,(3,32))
  for target in ([30],[31],[30,31],[31,31],[]):
   l,g=loss_gradient32(a,target);bl,bg=brute(a,target);self.assertAlmostEqual(l,bl,places=12);np.testing.assert_allclose(g,bg,rtol=0,atol=2e-13)
 def test_new_class_score_derivatives(self):
  a=np.random.default_rng(1711).normal(0,.7,(3,32));l,g=loss_gradient32(a,[30,31])
  for i in ((0,30),(1,31),(2,0),(2,17)):
   b=a.copy();c=a.copy();b[i]+=1e-5;c[i]-=1e-5;d=(loss_gradient32(b,[30,31])[0]-loss_gradient32(c,[30,31])[0])/(2e-5);self.assertAlmostEqual(d,g[i],places=8)
 def test_blank_only_loss_and_empty_time(self):
  l,g=loss_gradient32(np.zeros((3,32)),[]);self.assertAlmostEqual(l,3*math.log(32));self.assertAlmostEqual(g[0,0],1/32-1);self.assertAlmostEqual(g[0,31],1/32);self.assertEqual(loss_gradient32(np.zeros((0,32)),[])[0],0)
 def test_repetition_needs_blank(self):
  with self.assertRaises(ValueError):loss_gradient32(np.zeros((2,32)),[31,31])
  l,g=loss_gradient32(np.zeros((3,32)),[31,31]);self.assertAlmostEqual(l,3*math.log(32));self.assertAlmostEqual(g[1,0],1/32-1)
 def test_common_forward30_equivalence(self):
  from src.imaging.nonlinear_ctc import initialize
  p=initialize(3,2,30,171);X=np.array([[.2,.3,1],[.4,.1,1]]);q=dict(W1=p['W1'].copy(),W2=np.column_stack([p['W2'],np.zeros((3,2))]));a,h,e=forward(X,p);b,j,f=forward32(X,q);np.testing.assert_array_equal(a,b[:,:30]);np.testing.assert_array_equal(h,j);np.testing.assert_array_equal(e,f)
 def test_old30_loss_embedding(self):
  from src.imaging.ctc_numpy import loss_gradient
  a=np.random.default_rng(1712).normal(0,.7,(3,30));b=np.column_stack([a,np.full((3,2),-10000.)]);l,g=loss_gradient(a,[1,3]);m,h=loss_gradient32(b,[1,3]);self.assertAlmostEqual(l,m,places=12);np.testing.assert_allclose(g,h[:,:30],rtol=0,atol=1e-13);np.testing.assert_array_equal(h[:,30:],0)
 def test_shared_small_beam_equivalence(self):
  a=np.random.default_rng(1713).normal(0,.7,(4,3));self.assertEqual(prefix_beam(a,32),prefix_beam_export32(a,32))
 def test_full32_one_frame_distribution(self):
  a=np.arange(32,dtype=float)[None,:]/10;r=prefix_beam_export32(a,256);d=exact_distribution(a);self.assertFalse(r['probabilities_are_pruned_lower_bounds']);self.assertEqual(len(r['hypotheses']),32)
  for z in r['hypotheses']:self.assertAlmostEqual(z['stored_log_probability'],d[tuple(z['labels'])],places=12)
 def test_full32_two_frame_selected_masses(self):
  a=np.random.default_rng(1714).normal(0,.7,(2,32));r=prefix_beam_export32(a,256);d=exact_distribution(a);self.assertEqual(len(d),962);self.assertTrue(r['probabilities_are_pruned_lower_bounds'])
  for z in r['hypotheses']:self.assertAlmostEqual(z['stored_log_probability'],d[tuple(z['labels'])],places=12)
 def test_repeated_new_beam_label(self):
  a=np.full((3,32),-100.);a[0,31]=100;a[1,0]=100;a[2,31]=100;self.assertEqual(prefix_beam_export32(a,32)['labels'],[31,31])
 def test_literal_mapping(self):
  cps=[1488,39,58,0xfb4f,32,1498];self.assertEqual(decode32(encode32(cps)),cps);self.assertEqual(encode32([39,58]),[30,31])
  for bad in ([47],[40],[183],[True],[0]):
   with self.assertRaises(ValueError):encode32(bad)
 def test_objective_gradients_and_empty_coefficient(self):
  p=initialize32(3,2,171);X=np.array([[.2,.3,1],[.4,.1,1],[.1,.5,1]])
  for target in ([30,31],[]):
   loss,g=objective32(X,p,target,4)
   for key,index in [('W1',(0,0)),('W1',(2,1)),('W2',(0,30)),('W2',(2,31)),('W2',(1,0))]:
    a={k:v.copy() for k,v in p.items()};b={k:v.copy() for k,v in p.items()};a[key][index]+=1e-5;b[key][index]-=1e-5;d=(objective32(X,a,target,4)[0]-objective32(X,b,target,4)[0])/(2e-5);self.assertAlmostEqual(d,g[key][index],places=7)
   l,h=objective32(X,p,target,1);coef=4 if not target else 1;self.assertAlmostEqual(loss,coef*l)
   for k in g:np.testing.assert_array_equal(g[k],coef*h[k])
 def test_shift_and_input_preservation(self):
  a=np.random.default_rng(1715).normal(0,.7,(3,32));b=a.copy();l,g=loss_gradient32(a,[31]);m,h=loss_gradient32(a+np.array([[100],[-200],[30]]),[31]);self.assertAlmostEqual(l,m,places=12);np.testing.assert_allclose(g,h,atol=1e-13);np.testing.assert_array_equal(a,b)
 def test_init_dimensions_and_caps(self):
  p=initialize32(81,41,171);self.assertEqual(p['W1'].shape,(81,41));self.assertEqual(p['W2'].shape,(42,32));self.assertTrue(np.all(p['W2'][-1]==0))
  for args in ((257,41),(81,129),(True,41)):
   with self.assertRaises(ValueError):initialize32(*args)
 def test_invalid_scores_targets_bias_and_beamcaps(self):
  for a in (np.zeros((513,32)),np.zeros((2,30)),np.full((1,32),np.nan),np.full((1,32),10001.)):
   with self.assertRaises(ValueError):loss_gradient32(a,[])
  for target in ([0],[32],[True]):
   with self.assertRaises(ValueError):loss_gradient32(np.zeros((3,32)),target)
  with self.assertRaises(ValueError):forward32(np.zeros((3,3)),initialize32(3,2))
  with self.assertRaises(ValueError):prefix_beam_export32(np.zeros((2,33)),32)
 def test_toy_update_checkpoint_and_scoring(self):
  p=initialize32(3,2,171);X=np.array([[.2,.3,1],[.4,.1,1],[.1,.5,1]]);loss,g=objective32(X,p,[30,31]);opt=JointAdam(p);opt.update(p,g);row=dict(index='toy',role='source_free',features=X,target_labels=[30,31])
  for mode in ('greedy','beam32'):self.assertEqual(score32(row,p,mode)['target_codepoints'],[39,58])
  with tempfile.TemporaryDirectory(dir='cache') as d:
   q=Path(d)/'toy.npz';native_verified_npz(q,dict(W1=p['W1'],W2=p['W2'],steps=np.array(opt.steps)))
   with np.load(q) as a:
    for k in p:np.testing.assert_array_equal(p[k],a[k])
if __name__=='__main__':unittest.main()
