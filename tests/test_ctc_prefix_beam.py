import unittest,itertools,math
import numpy as np
from src.imaging.ctc_prefix_beam import prefix_beam

def exact_distribution(a,blank=0):
 a=np.asarray(a,dtype=float);T,C=a.shape
 if T:
  maxima=a.max(axis=1,keepdims=True);logp=a-maxima-np.log(np.exp(a-maxima).sum(axis=1,keepdims=True))
 else:logp=a.copy()
 grouped={}
 for path in itertools.product(range(C),repeat=T):
  labels=tuple(k for k,g in itertools.groupby(path) if k!=blank);grouped.setdefault(labels,[]).append(sum(float(logp[t,k]) for t,k in enumerate(path)))
 result={}
 for labels,values in grouped.items():top=max(values);result[labels]=top+math.log(math.fsum(math.exp(v-top) for v in values))
 return result

class PrefixBeamTests(unittest.TestCase):
 def test_greedy_is_not_sequence_MAP(self):
  a=np.log([[.6,.4],[.6,.4]]);r=prefix_beam(a,8);self.assertEqual(r['labels'],[1]);self.assertAlmostEqual(math.exp(r['stored_log_probability']),.64);self.assertAlmostEqual(exact_distribution(a)[()],math.log(.36))
 def test_full_exact_probabilities(self):
  a=np.array([[.2,-.3,.5],[.1,.7,-.2],[.4,-.1,.2]]);r=prefix_beam(a,256);d=exact_distribution(a);self.assertEqual(len(r['hypotheses']),len(d));self.assertFalse(r['probabilities_are_pruned_lower_bounds'])
  for h in r['hypotheses']:self.assertAlmostEqual(h['stored_log_probability'],d[tuple(h['labels'])])
 def test_empty_time(self):r=prefix_beam(np.zeros((0,3)));self.assertEqual(r['labels'],[]);self.assertEqual(r['retained_log_mass'],0)
 def test_nondefault_blank(self):
  a=np.array([[2.,0,-1],[-1,0,2],[2,0,-1]]);r=prefix_beam(a,256,blank=2);d=exact_distribution(a,blank=2)
  for h in r['hypotheses']:self.assertAlmostEqual(h['stored_log_probability'],d[tuple(h['labels'])])
 def test_repeated_labels_need_blank(self):r=prefix_beam(np.array([[-100,100],[100,-100],[-100,100.]]),32);self.assertEqual(r['labels'],[1,1])
 def test_pruning_is_lower_bound(self):
  a=np.zeros((4,3));r=prefix_beam(a,1);d=exact_distribution(a);self.assertTrue(r['pruned_frames']>0)
  for h in r['hypotheses']:self.assertLessEqual(h['stored_log_probability'],d[tuple(h['labels'])]+1e-12)
 def test_shift_invariance(self):
  a=np.array([[.2,-.3],[.7,-.1],[.1,.5]]);r=prefix_beam(a,8);s=prefix_beam(a+np.array([[100],[-200],[40]]),8);self.assertEqual(r['labels'],s['labels']);self.assertAlmostEqual(r['stored_log_probability'],s['stored_log_probability'])
 def test_extreme_finite(self):r=prefix_beam(np.array([[1000,-1000],[-1000,1000.]]),8);self.assertTrue(math.isfinite(r['stored_log_probability']))
 def test_blank_only(self):r=prefix_beam(np.zeros((4,1)),8);self.assertEqual(r['labels'],[]);self.assertEqual(r['retained_log_mass'],0)
 def test_caps_invalid(self):
  for a in (np.zeros((513,2)),np.zeros((2,31)),np.array([[np.nan,0]])):
   with self.assertRaises(ValueError):prefix_beam(a,8)
  for b in (0,257):
   with self.assertRaises(ValueError):prefix_beam(np.zeros((2,2)),b)
if __name__=='__main__':unittest.main()
