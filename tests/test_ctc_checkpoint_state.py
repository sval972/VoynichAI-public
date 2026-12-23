import unittest
import numpy as np
from src.imaging.ctc_checkpoint_state import restore_arm
from src.imaging.nonlinear_ctc import initialize,JointAdam,objective_gradients
from src.imaging.balanced_fit import BalancedCycles,empty_recipe
class ContinuationTests(unittest.TestCase):
 def snapshot(self,p,opt):
  a={'test_steps':np.array(opt.steps)}
  for k,v in p.items():a['test_'+k]=v.copy();a['test_m_'+k]=opt.m[k].copy();a['test_v_'+k]=opt.v[k].copy()
  return a
 def fixture(self):
  p=initialize(3,2,3,seed=13);return p,JointAdam(p)
 def update(self,p,opt,i):
  X=np.array([[.2,.3,1],[.1,.4,1],[.3,.1,1],[.5,-.1,1]])
  if i%2:X[:,:-1]=0
  target=[] if i%2 else [1,2];loss,g=objective_gradients(X,p,target);opt.update(p,g)
 def test_uninterrupted_equivalence(self):
  p,a=self.fixture();q,b=self.fixture()
  for i in range(12):self.update(p,a,i)
  for i in range(6):self.update(q,b,i)
  q,b=restore_arm(self.snapshot(q,b),'test')
  for i in range(6,12):self.update(q,b,i)
  self.assertEqual(a.steps,b.steps)
  for k in p:
   np.testing.assert_array_equal(p[k],q[k]);np.testing.assert_array_equal(a.m[k],b.m[k]);np.testing.assert_array_equal(a.v[k],b.v[k])
 def test_no_alias_or_input_mutation(self):
  p,opt=self.fixture();a=self.snapshot(p,opt);q,b=restore_arm(a,'test');q['W1'][0,0]=99;b.m['W1'][0,0]=99;self.assertNotEqual(a['test_W1'][0,0],99);self.assertEqual(a['test_m_W1'][0,0],0)
 def test_invalid_step(self):
  p,o=self.fixture()
  for step in (np.array(-1),np.array(1.),np.array([1])):
   a=self.snapshot(p,o);a['test_steps']=step
   with self.assertRaises(ValueError):restore_arm(a,'test')
 def test_invalid_moments(self):
  p,o=self.fixture()
  for field,value in [('test_v_W1',np.full_like(p['W1'],-1)),('test_m_W1',np.zeros((1,1))),('test_m_W1',np.full_like(p['W1'],np.nan))]:
   a=self.snapshot(p,o);a[field]=value
   with self.assertRaises(ValueError):restore_arm(a,'test')
 def test_invalid_parameter(self):
  p,o=self.fixture();a=self.snapshot(p,o);a['test_W2']=np.zeros((2,3))
  with self.assertRaises(ValueError):restore_arm(a,'test')
 def test_sampler_continuation(self):
  groups={'a':list(range(47)),'b':list(range(8)),'c':list(range(29)),'d':list(range(8))};a=BalancedCycles(groups);full=[a.next() for _ in range(600)];b=BalancedCycles(groups)
  for _ in range(200):b.next()
  self.assertEqual([b.next() for _ in range(400)],full[200:])
 def test_empty_occurrence_continuation(self):
  recipes=[empty_recipe(i,100) for i in range(6405)];self.assertEqual([empty_recipe(i,100) for i in range(6400,6405)],recipes[6400:])
if __name__=='__main__':unittest.main()
