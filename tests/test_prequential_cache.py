import unittest,itertools,math,json
from fractions import Fraction
from src.statistics.prequential_cache import PrequentialLengthCache

class PrequentialCacheTests(unittest.TestCase):
 def test_prefix_normalization(self):
  q={'a':.25,'b':.75};cache=PrequentialLengthCache()
  for observed in ('a','a','b','a'):
   self.assertAlmostEqual(sum(2**-cache.score(w,-math.log2(p))['nll_bits'] for w,p in q.items()),1,places=14);cache.predict_and_observe(observed,-math.log2(q[observed]))
 def test_no_current_token_leak(self):
  cache=PrequentialLengthCache();first=cache.predict_and_observe('a',3);self.assertEqual(first['prior_count'],0);self.assertEqual(first['bucket_total'],0);self.assertEqual(first['nll_bits'],3);second=cache.predict_and_observe('a',3);self.assertEqual(second['prior_count'],1);self.assertEqual(second['bucket_total'],1)
 def test_length_isolation(self):
  cache=PrequentialLengthCache();cache.observe('a');self.assertEqual(cache.score('aa',2)['bucket_total'],0);self.assertEqual(cache.score('b',2)['bucket_total'],1)
 def test_rational_sequence_probability(self):
  q={'a':Fraction(1,4),'b':Fraction(3,4)}
  for seq in itertools.product(q,repeat=4):
   cache=PrequentialLengthCache();bits=0.;exact=Fraction(1);counts={'a':0,'b':0}
   for i,w in enumerate(seq):bits+=cache.predict_and_observe(w,-math.log2(float(q[w])))['nll_bits'];exact*=Fraction(counts[w]+20*q[w],i+20);counts[w]+=1
   self.assertAlmostEqual(bits,math.log2(exact.denominator)-math.log2(exact.numerator),places=12)
 def test_permutation_invariance(self):
  q={'a':.125,'b':.875};values=[]
  for seq in set(itertools.permutations('aaabbb')):
   cache=PrequentialLengthCache();values.append(sum(cache.predict_and_observe(w,-math.log2(q[w]))['nll_bits'] for w in seq))
  self.assertLess(max(values)-min(values),1e-12)
 def test_very_small_base_stays_finite(self):
  cache=PrequentialLengthCache();first=cache.predict_and_observe('a',9000);second=cache.predict_and_observe('a',9000);self.assertEqual(first['nll_bits'],9000);self.assertAlmostEqual(second['nll_bits'],math.log2(21),places=12)
 def test_one_point_base(self):
  cache=PrequentialLengthCache()
  for i in range(20):self.assertAlmostEqual(cache.predict_and_observe('a',0)['nll_bits'],0,places=12)
 def test_exact_state_resume(self):
  cache=PrequentialLengthCache()
  for w,b in (('a',1),('bb',2),('a',1),('cc',2)):cache.predict_and_observe(w,b)
  other=PrequentialLengthCache.from_snapshot(json.loads(json.dumps(cache.snapshot())));self.assertEqual(other.snapshot(),cache.snapshot())
  for w,b in (('bb',2),('b',1),('cc',2)):self.assertEqual(other.predict_and_observe(w,b),cache.predict_and_observe(w,b))
 def test_reset_and_score_no_mutation(self):
  cache=PrequentialLengthCache();cache.observe('a');before=cache.snapshot();cache.score('b',2);self.assertEqual(cache.snapshot(),before);cache.reset();self.assertEqual(cache.score('a',1)['bucket_total'],0)
 def test_invalid_inputs(self):
  for alpha in (0,-1,float('nan'),float('inf'),True,10001):
   with self.assertRaises(ValueError):PrequentialLengthCache(alpha)
  cache=PrequentialLengthCache()
  for token,bits in (('',1),('a b',1),('a'*257,1),('a',-1),('a',float('inf')),('a',float('nan')),('a',True),('a',10001)):
   with self.assertRaises(ValueError):cache.predict_and_observe(token,bits)
  self.assertEqual(cache.snapshot()['counts'],[])
 def test_occurrence_cap_preserves_state(self):
  cache=PrequentialLengthCache.from_snapshot(dict(format='length-cache-v1',alpha=20,counts=[dict(length=1,tokens=[['a',1000000]])]));before=cache.snapshot()
  with self.assertRaises(ValueError):cache.observe('a')
  self.assertEqual(cache.snapshot(),before)
 def test_type_cap_preserves_state(self):
  cache=PrequentialLengthCache()
  for i in range(10000):cache.observe('x'+str(i))
  before=cache.snapshot()
  with self.assertRaises(ValueError):cache.observe('novel')
  self.assertEqual(cache.snapshot(),before)
 def test_invalid_state(self):
  for state in ({'format':'length-cache-v1','alpha':20,'counts':[{'length':1,'tokens':[['a',0]]}]},{'format':'length-cache-v1','alpha':20,'counts':[{'length':2,'tokens':[['a',1]]}]},{'format':'length-cache-v1','alpha':20,'counts':[{'length':1,'tokens':[['a',1000001]]}]},{'format':'wrong','alpha':20,'counts':[]}):
   with self.assertRaises(ValueError):PrequentialLengthCache.from_snapshot(state)

if __name__=='__main__':unittest.main()
