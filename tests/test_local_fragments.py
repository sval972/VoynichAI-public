import unittest,random
from collections import Counter
from src.statistics.local_fragments import chunk_order,reorder,metrics,actual_orders,reference_orders
class FragmentTests(unittest.TestCase):
 def test_partition(self):
  for n in range(25):
   for k in [1,2,4,8]:
    p=chunk_order(n,k,random.Random(15));self.assertEqual(sorted(p),list(range(n)))
    for start in range(0,n,k):
     part=list(range(start,min(n,start+k)));at=p.index(start);self.assertEqual(p[at:at+len(part)],part)
 def test_empty_singleton(self):self.assertEqual(chunk_order(0,4,random.Random(1)),[]);self.assertEqual(chunk_order(1,4,random.Random(1)),[0])
 def test_validation(self):
  for n,k in [(-1,2),(1,0),(1,-2),(1,True)]:
   with self.assertRaises(ValueError):chunk_order(n,k,random.Random())
 def test_identity_vs_values(self):
  r=dict(token_ids=['a','b'],lengths=[1,1],candidates=[['x'],['x']]);m=metrics(r,[1,0],1);self.assertEqual((m['identity_moved'],m['candidate_values_changed'],m['retained_adjacent_pairs']),(2,0,0))
 def test_reorder_fields(self):
  r=dict(token_ids=['a','b'],lengths=[1,2],candidates=[['x'],['yz']],group='g');q=reorder(r,[1,0]);self.assertEqual((q['token_ids'],q['lengths'],q['candidates']),(['b','a'],[2,1],[['yz'],['x']]))
  with self.assertRaises(ValueError):reorder(r,[1,1])
 def test_determinism(self):
  r=[dict(lengths=list(range(20)))];self.assertEqual(actual_orders(r,'EN_LETTERS','K4_S0'),actual_orders(r,'EN_LETTERS','K4_S0'))
 def test_conditioned(self):
  r=[dict(lengths=[1,2,1,3,2,1])]
  for rep in range(100):
   p=reference_orders(r,'EN_LETTERS','K2_S0','LENGTH',rep)[0];self.assertEqual([r[0]['lengths'][i] for i in p],r[0]['lengths']);self.assertEqual(sorted(p),list(range(6)))
 def test_baseline(self):self.assertEqual(actual_orders([dict(lengths=[2,3,4])],'HE_FINAL','NATURAL'),[[0,1,2]])
if __name__=='__main__':unittest.main()
