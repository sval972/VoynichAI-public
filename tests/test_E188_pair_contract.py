import unittest,itertools,math
from tools.E187_pair_helpers import case_rows
from src.statistics.literal_pair_allocation import counts,buckets,expected_counts
from tools.E188_pair_helpers import prepared_counter,contrast,holm,rng_for
class Fixtures(unittest.TestCase):
 def test_fast_count_exhaustive(self):
  count=0
  for rows in case_rows().values():
   fast=prepared_counter(rows)
   for scope in ('page','line'):
    groups=list(buckets(rows,scope).values())
    for choice in itertools.product(*(list(itertools.permutations(s)) for s in groups)):
     ids=list(range(len(rows)))
     for a,b in zip(groups,choice):
      for i,j in zip(a,b):ids[i]=j
     self.assertEqual(fast(ids),counts(rows,ids));count+=1
  self.assertEqual(count,553)
 def test_exact_tail(self):
  m=dict(numerator=3,denominator=2,value=1.5);z=contrast(1,[2]*999,m);self.assertEqual(z['two_sided_conditional_tail'],1);self.assertEqual(contrast(0,[1]*999,m)['two_sided_conditional_tail'],.001)
 def test_holm_known(self):
  p={str(i):.001 if i<2 else .02 if i==2 else 1 for i in range(12)};z=holm(p);self.assertEqual(z['0'],.012);self.assertEqual(z['1'],.012);self.assertEqual(z['2'],.2);self.assertEqual(z['3'],1)
 def test_holm_order(self):
  p={str(i):(i+1)/1000 for i in range(12)};self.assertEqual(holm(p),holm(dict(reversed(list(p.items())))))
 def test_rng(self):
  self.assertEqual([rng_for('x','page').random() for _ in range(3)],[rng_for('x','page').random() for _ in range(3)]);self.assertNotEqual(rng_for('x','page').random(),rng_for('x','line').random())
 def test_invalid(self):
  with self.assertRaises(ValueError):contrast(1,[1],dict(numerator=0,denominator=1))
  with self.assertRaises(ValueError):holm({'a':.1})
if __name__=='__main__':unittest.main()
