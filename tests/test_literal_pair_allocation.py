import unittest,itertools,random
from fractions import Fraction
from src.statistics.literal_pair_allocation import checked_rows,buckets,counts,expected_counts,allocated_indices,exact_deviation_extreme
from tools.E187_pair_helpers import case_rows
class Fixtures(unittest.TestCase):
 def test_geometry_roles(self):
  z=case_rows()['singleton_immobile'];self.assertEqual([a['role'] for a in z],['single','first','last','single'])
 def test_observed_manual(self):
  z=case_rows();self.assertEqual(counts(z['between_lines'])['all_pairs'],12);self.assertEqual(counts(z['between_lines'])['adjacent'],6);self.assertEqual(counts(z['mixed_lines'])['all_pairs'],4);self.assertEqual(counts(z['mixed_lines'])['adjacent'],0)
 def test_without_replacement(self):
  rows=checked_rows([dict(page='P1',locus_id='P1.L1',token_index=i,token=w) for i,w in enumerate('aaaab')]);m=expected_counts(rows,'line');self.assertEqual(Fraction(m['all_pairs']['numerator'],m['all_pairs']['denominator']),6)
 def test_different_lengths(self):
  rows=checked_rows([dict(page='P1',locus_id='P1.L1',token_index=i,token=w) for i,w in enumerate(['a','bb'])]);self.assertEqual(expected_counts(rows,'page')['adjacent']['value'],0)
 def test_one_slot(self):
  rows=checked_rows([dict(page='P1',locus_id='P1.L1',token_index=0,token='a')]);self.assertEqual(expected_counts(rows,'line')['all_pairs']['value'],0)
 def test_shuffle_contract(self):
  rows=case_rows()['unequal_lines']
  for scope in ('page','line'):
   i=allocated_indices(rows,scope,random.Random(123));self.assertEqual(sorted(i),list(range(len(rows))))
   for a,b in enumerate(i):self.assertEqual((rows[a]['length'],rows[a]['role']), (rows[b]['length'],rows[b]['role']));self.assertEqual(rows[a]['page'],rows[b]['page'])
 def test_line_all_pair_invariance(self):
  for rows in case_rows().values():
   for seed in range(10):self.assertEqual(counts(rows,allocated_indices(rows,'line',random.Random(seed)))['all_pairs'],counts(rows)['all_pairs'])
 def test_relabel(self):
  rows=case_rows()['mixed_lines'];other=[{**r,'token':{'a':'x','b':'y'}[r['token']]} for r in rows];self.assertEqual(expected_counts(rows,'page'),expected_counts(other,'page'));self.assertEqual(counts(rows),counts(other))
 def test_exact_ties(self):
  mean=dict(numerator=3,denominator=2);self.assertTrue(exact_deviation_extreme(2,1,mean));self.assertFalse(exact_deviation_extreme(1,0,mean))
 def test_exhaustive_small(self):
  rows=case_rows()['ordered_line'];positions=list(buckets(rows,'line').values());values=[]
  for choice in itertools.product(*(list(itertools.permutations(p)) for p in positions)):
   ids=list(range(len(rows)))
   for pos,don in zip(positions,choice):
    for a,b in zip(pos,don):ids[a]=b
   values.append(counts(rows,ids))
  expected=expected_counts(rows,'line')
  for k in ('all_pairs','adjacent'):self.assertEqual(Fraction(sum(v[k] for v in values),len(values)),Fraction(expected[k]['numerator'],expected[k]['denominator']))
 def test_bad_geometry(self):
  with self.assertRaises(ValueError):checked_rows([dict(page='P1',locus_id='P2.L1',token_index=0,token='a')])
  with self.assertRaises(ValueError):checked_rows([dict(page='P1',locus_id='P1.L1',token_index=1,token='a')])
 def test_bad_scope_permutation(self):
  z=case_rows()['ordered_line']
  with self.assertRaises(ValueError):buckets(z,'unknown')
  with self.assertRaises(ValueError):counts(z,[0]*len(z))
if __name__=='__main__':unittest.main()
