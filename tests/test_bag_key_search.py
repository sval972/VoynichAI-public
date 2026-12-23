import unittest,itertools
from collections import Counter
from src.models.bag_key_search import encode_counts,invert,Objective,initial_key,validate_request,search

def request():return dict(view='fixture',view_index=0,alphabet=['a','b','c'],fit_words=[dict(word='a',count=4),dict(word='bc',count=2)],cipher_bags=[dict(counts=[[0,1]],weight=3),dict(counts=[[1,1],[2,1]],weight=2)],base=4,settings=dict(steps=5000,start_count=4,temperature_start=20.0,temperature_end=0.2,greedy_steps=25))
class SearchTests(unittest.TestCase):
 def test_radix_injective(self):
  counts=list(itertools.product(range(4),repeat=3));codes=[encode_counts(enumerate(c),[1,4,16]) for c in counts];self.assertEqual(len(set(codes)),len(counts))
 def test_radix_requires_valid_base(self):
  r=request();r['base']=2
  with self.assertRaises(AssertionError):validate_request(r)
 def test_inverse(self):
  key=[2,0,1];inverse=invert(key);self.assertEqual([inverse[key[i]] for i in range(3)],list(range(3)))
 def test_bad_permutation(self):
  with self.assertRaises(AssertionError):invert([1,1])
 def test_incremental_all_permutations(self):
  r=request()
  for key in itertools.permutations(range(3)):
   o=Objective(r,key)
   for pair in o.pairs:
    new=list(key);i,j=pair;new[i],new[j]=new[j],new[i];direct=Objective(r,new);delta,changes=o.trial(pair);self.assertEqual(o.score+delta,direct.score)
    o.apply(pair,delta,changes);self.assertEqual(o.codes,direct.codes);o.restore(key)
 def test_weight_conservation(self):self.assertEqual(sum(Objective(request(),[0,1,2]).weights),5)
 def test_score_hits_only(self):self.assertEqual(Objective(request(),[0,1,2]).score,5)
 def test_frequency_start(self):self.assertEqual(initial_key(request(),0),[0,1,2])
 def test_random_start_fixed(self):self.assertEqual(initial_key(request(),2),initial_key(request(),2))
 def test_truth_field_rejected(self):
  r=request();r['truth']=[0,1,2]
  with self.assertRaises(AssertionError):validate_request(r)
 def test_equal_bag_counts_no_change(self):
  o=Objective(request(),[0,1,2]);d,changes=o.trial((1,2));self.assertEqual(d,0);self.assertEqual(changes,[])
 def test_greedy_tiny_optimum(self):
  o=Objective(request(),[1,0,2]);pairs=o.pairs;ds=[o.trial(p)[0] for p in pairs];p=pairs[ds.index(max(ds))];d,c=o.trial(p);o.apply(p,d,c);self.assertEqual(o.score,max(Objective(request(),key).score for key in itertools.permutations(range(3))))

 def test_best_so_far_and_fixed_budget(self):
  r=search(request(),1);self.assertEqual(len(r['annealing']),5000);self.assertGreaterEqual(r['final_score'],max([r['initial_score']]+[x['score'] for x in r['annealing']]))
  best=r['initial_score']
  for x in r['annealing']:
   best=max(best,x['score']);self.assertEqual(x['best_score'],best)
 def test_deterministic_replay(self):self.assertEqual(search(request(),3),search(request(),3))
