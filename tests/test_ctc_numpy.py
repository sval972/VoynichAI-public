import unittest,itertools,math
import numpy as np
from src.imaging.ctc_numpy import collapse,greedy_decode,edit_distance,loss_gradient

def brute(a,target,blank=0):
 a=np.asarray(a,dtype=float);T,C=a.shape
 if T==0:return (0.,np.zeros_like(a)) if not target else (math.inf,np.zeros_like(a))
 m=a.max(axis=1,keepdims=True);logp=a-m-np.log(np.exp(a-m).sum(axis=1,keepdims=True));valid=[]
 for path in itertools.product(range(C),repeat=T):
  out=[];previous=None
  for k in path:
   if k!=previous and k!=blank:out.append(k)
   previous=k
  if out==list(target):valid.append((path,sum(logp[t,k] for t,k in enumerate(path))))
 if not valid:return math.inf,np.zeros_like(a)
 largest=max(v for _,v in valid);weights=np.array([math.exp(v-largest) for _,v in valid]);total=float(weights.sum());posterior=np.zeros_like(a)
 for (path,_),w in zip(valid,weights/total):
  for t,k in enumerate(path):posterior[t,k]+=w
 return -(largest+math.log(total)),np.exp(logp)-posterior

class CTCTests(unittest.TestCase):
 def test_blank_repeated_collapse(self):self.assertEqual(collapse([0,1,1,0,1,2,2,0]),[1,1,2])
 def test_greedy(self):self.assertEqual(greedy_decode([[0,2],[0,2],[2,0],[0,2]]),[1,1])
 def test_empty_target(self):
  a=np.zeros((3,2));loss,g=loss_gradient(a,[]);self.assertAlmostEqual(loss,3*math.log(2));np.testing.assert_allclose(g,[[ -.5,.5]]*3)
 def test_empty_time(self):self.assertEqual(loss_gradient(np.zeros((0,2)),[])[0],0)
 def test_infeasible_repeat(self):
  with self.assertRaises(ValueError):loss_gradient(np.zeros((2,2)),[1,1])
 def test_repeated_requires_blank(self):
  a=np.zeros((3,2));loss,g=loss_gradient(a,[1,1]);self.assertAlmostEqual(loss,3*math.log(2));np.testing.assert_allclose(g,[[.5,-.5],[-.5,.5],[.5,-.5]])
 def test_independent_fixture(self):
  a=np.array([[.5,-.2,.1],[-.4,.3,.8],[.2,.1,-.1]]);l,g=loss_gradient(a,[1,2]);bl,bg=brute(a,[1,2]);self.assertAlmostEqual(l,bl);np.testing.assert_allclose(g,bg,atol=1e-12)
 def test_nonzero_blank(self):
  a=np.array([[.1,.3,-.2],[.6,-.5,.2]]);l,g=loss_gradient(a,[0],blank=2);bl,bg=brute(a,[0],blank=2);self.assertAlmostEqual(l,bl);np.testing.assert_allclose(g,bg,atol=1e-12)
 def test_shift_invariance(self):
  a=np.array([[.2,-.4],[.8,.1],[-.2,.6]]);l,g=loss_gradient(a,[1]);l2,g2=loss_gradient(a+np.array([[100],[-200],[50]]),[1]);self.assertAlmostEqual(l,l2);np.testing.assert_allclose(g,g2,atol=1e-12)
 def test_bad_inputs(self):
  for a,t in ((np.zeros((2,2)),[0]),(np.zeros((2,2)),[2]),(np.array([[np.nan,0]]),[1]),(np.zeros((0,2)),[1])):
   with self.assertRaises(ValueError):loss_gradient(a,t)
 def test_edit_known(self):self.assertEqual(edit_distance('kitten','sitting'),3);self.assertEqual(edit_distance('',[1,2]),2);self.assertEqual(edit_distance([1,2],[]),2)
 def test_extreme_finite(self):
  a=np.array([[1000,-1000,500],[-1000,1000,-500],[1000,-1000,500]],float);l,g=loss_gradient(a,[1]);bl,bg=brute(a,[1]);self.assertAlmostEqual(l,bl);np.testing.assert_allclose(g,bg,atol=1e-8)
if __name__=='__main__':unittest.main()
