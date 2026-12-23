import unittest,itertools,random
from src.statistics.order_exception_bounds import bounds

def rows(words):return [dict(id=f'w{i:04d}',units=list(w)) for i,w in enumerate(words)]
def optimum(words):
 alphabet=sorted({u for w in words for u in w});best=len(words)
 for order in itertools.permutations(alphabet):
  rank={u:i for i,u in enumerate(order)};bad=sum(any(rank[a]>rank[b] for a,b in zip(w,w[1:])) for w in words);best=min(best,bad)
 return best
class BoundTests(unittest.TestCase):
 def check(self,words):
  b=bounds(rows(words));o=optimum(words);self.assertLessEqual(b['lower_bound'],o);self.assertLessEqual(o,b['upper_bound']);return b
 def test_sorted(self):
  b=self.check(['aa','aabb','bcc','c']);self.assertEqual((b['lower_bound'],b['upper_bound']),(0,0))
 def test_mandatory(self):self.assertEqual(self.check(['aba','abba','aaa'])['lower_bound'],2)
 def test_pair(self):self.assertEqual(self.check(['ab','ba'])['lower_bound'],1)
 def test_duplicates(self):self.assertEqual(self.check(['ab']*5+['ba']*3)['lower_bound'],3)
 def test_three_cycle(self):
  b=self.check(['ab','bc','ca']);self.assertEqual((b['lower_bound'],b['upper_bound']),(0,1))
 def test_global_transitive_conflict(self):self.assertEqual(self.check(['axb','bya'])['lower_bound'],1)
 def test_exhaustive_documents(self):
  words=['a','b','c','ab','ba','bc','cb','ac','ca','aba','abc','cba']
  for doc in itertools.combinations_with_replacement(words,3):self.check(doc)
 def test_random_noise(self):
  rng=random.Random(50)
  for trial in range(100):
   words=[''.join(sorted(rng.choices('abcd',k=rng.randrange(1,7)))) for _ in range(12)];changed=0
   for i in range(4):
    old=words[i];new=list(old);rng.shuffle(new);words[i]=''.join(new);changed+=words[i]!=old
   b=self.check(words);self.assertLessEqual(b['lower_bound'],changed)
 def test_renaming_and_reverse(self):
  words=['abc','bca','ca','aba','ab'];self.check(words);self.check([w[::-1] for w in words]);self.check([['U3' if u=='a' else 'U1' if u=='b' else 'U2' for u in w] for w in words])
 def test_disjoint(self):
  b=self.check(['abc','cba','bac','ab','ba']);ids=[i for c in b['certificates'] for i in [c['forward_id'],c['reverse_id']]];self.assertEqual(len(ids),len(set(ids)));self.assertFalse(set(ids)&set(b['mandatory_ids']))
 def test_deterministic(self):
  r=rows(['ab','ba','abc','bc']);self.assertEqual(bounds(r),bounds(r[::-1]))
 def test_input_guard(self):
  with self.assertRaises(ValueError):bounds([])
  with self.assertRaises(ValueError):bounds([dict(id='x',units=['a']),dict(id='x',units=['b'])])
if __name__=='__main__':unittest.main()
