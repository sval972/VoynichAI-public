import unittest,math
from src.statistics.matched_prediction import BoundaryPredictor,examples,evaluate,historical_folds,fold_support,draws,synthetic,population_mi
class MatchedPredictionTests(unittest.TestCase):
 def setUp(self):self.data=examples([[list(x) for x in ['ab','bc','ca','ab']],[list(x) for x in ['aa','bb','ab','ba']]])
 def test_positive_normalized_all_backoffs(self):
  m=BoundaryPredictor(self.data)
  for c,x in [((2,2,0),'b'),((3,3,2),'new'),((2,2,1),'new')]:
   values=[m.probabilities(i,c,x) for i in range(m.A)]
   for kind in ['U','CTX','EDGE']:self.assertAlmostEqual(sum(p[kind] for p in values),1);self.assertTrue(all(p[kind]>0 for p in values))
 def test_fit_only_vocabulary_unknown(self):
  m=BoundaryPredictor(self.data);before=m.snapshot();e={'x':'unseen','y':'UNKNOWN_REAL','c':(3,3,2)};p=m.predict(e);self.assertEqual(p['target_id'],0);self.assertFalse(p['known_target']);self.assertTrue(p['unseen_control']);self.assertTrue(p['unseen_edge_context']);self.assertTrue(p['unseen_ending']);self.assertEqual(before,m.snapshot())
 def test_exact_backoff_unseen_context(self):
  m=BoundaryPredictor(self.data);p=m.probabilities(1,(3,3,0),'new');self.assertEqual(p['U'],p['CTX']);self.assertEqual(p['CTX'],p['EDGE'])
 def test_supplied_length_bins_and_positions(self):
  e=examples([[[str(i)]*n for i,n in enumerate([1,2,8,4])]]);self.assertEqual([x['c'] for x in e],[(1,2,0),(2,3,1),(3,3,2)])
 def test_known_denominator_and_gain(self):
  m=BoundaryPredictor(self.data);ev=[self.data[0],{'x':'z','y':'z','c':(2,2,0)}];s,p=evaluate(m,ev);self.assertEqual(s['boundaries'],2);self.assertEqual(s['known_boundaries'],1)
  self.assertAlmostEqual(s['known_bits_per_boundary']['EDGE'],p[0]['bits']['EDGE']);self.assertAlmostEqual(s['gain']['CTX_minus_EDGE'],sum(x['bits']['CTX']-x['bits']['EDGE'] for x in p)/2)
 def test_all_unknown_sensitivity_is_null(self):
  m=BoundaryPredictor(self.data);s,_=evaluate(m,[{'x':'z','y':'z','c':(2,2,0)}]);self.assertEqual(s['known_boundaries'],0);self.assertIsNone(s['known_gain']['CTX_minus_EDGE'])
 def test_nonempty_and_four_word_requirement(self):
  with self.assertRaises(ValueError):BoundaryPredictor([])
  with self.assertRaises(ValueError):examples([[['a']]])
  with self.assertRaises(ValueError):evaluate(BoundaryPredictor(self.data),[])
 def test_group_folds_stable_and_balanced(self):
  ids=['g'+str(i) for i in range(13)];a=historical_folds(ids);self.assertEqual(a,historical_folds(list(reversed(ids))));self.assertEqual(sorted(list(a.values()).count(i) for i in range(5)),[2,2,3,3,3])
 def test_group_separation_nested_draws(self):
  pool=[{'group_id':'g'+str(i%10)} for i in range(1000)];folds={'g'+str(i):i%5 for i in range(10)};self.assertTrue(fold_support(pool,folds)['pass']);d=draws(pool,folds,'fp',0,0);self.assertTrue(set(d['fitting_128'])<=set(d['fitting_512']));self.assertFalse(set(d['fitting_512'])&set(d['evaluation']));self.assertEqual(d,draws(pool,folds,'fp',0,0));self.assertTrue(all(folds[pool[i]['group_id']]==0 for i in d['evaluation']))
 def test_failed_support_not_relaxed(self):
  pool=[{'group_id':'g'+str(i%5)} for i in range(700)];folds={'g'+str(i):i for i in range(5)};self.assertFalse(fold_support(pool,folds)['pass'])
 def test_synthetic_replay_and_perfect_coupling(self):
  a,b=synthetic(8,1.,3);self.assertEqual((a,b),synthetic(8,1.,3));self.assertEqual((len(a),len(b)),(512,64));self.assertTrue(all(w[j][0]==w[j-1][-1] for w in a+b for j in range(1,4)))
 def test_population_mi_endpoints(self):
  for k in [8,32]:self.assertAlmostEqual(population_mi(k,0),0);self.assertAlmostEqual(population_mi(k,1),math.log2(k));self.assertGreater(population_mi(k,.25),0)
if __name__=='__main__':unittest.main()
