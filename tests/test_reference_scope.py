import unittest,random
from collections import Counter
from src.statistics.reference_scope import groups,joint,edge_columns,group_summary
from src.statistics.edge_coupling import mutual_information
from src.statistics.development_models import seeded
class ReferenceScopeTests(unittest.TestCase):
 def test_scopes_and_encounter_order(self):
  windows=[{'segment_id':'z','group_id':'B'},{'segment_id':'z','group_id':'B'},{'segment_id':'a','group_id':'A'},{'segment_id':'y','group_id':'B'}]
  self.assertEqual([len(groups(windows,s)) for s in ['WINDOW','SEGMENT','GROUP','POOLED']],[4,3,2,1]);self.assertEqual(groups(windows,'GROUP')[0],{'key':['B'],'indices':[0,1,2,3,4,5,9,10,11]})
 def test_same_segment_name_different_group(self):
  g=groups([{'segment_id':'same','group_id':'event1'},{'segment_id':'same','group_id':'event2'}],'SEGMENT');self.assertEqual(len(g),2)
 def test_no_new_real_pairs(self):
  unitwindows=[[list(x) for x in ['ab','cd','ef','gh']],[list(x) for x in ['ij','kl','mn','op']]];a,b=edge_columns(unitwindows)
  self.assertEqual(list(zip(a,b)),[('b','c'),('d','e'),('f','g'),('j','k'),('l','m'),('n','o')]);self.assertNotIn(('h','i'),zip(a,b))
 def test_group_marginals_preserved(self):
  left=list('abcxyz');right=list('pqruvw');g=[{'indices':[0,1,2]},{'indices':[3,4,5]}];c=joint(left,right,g,random.Random(7))
  self.assertEqual(Counter({a:sum(n for (x,y),n in c.items() if x==a) for a in left}),Counter(left));self.assertEqual(Counter({b:sum(n for (x,y),n in c.items() if y==b) for b in right}),Counter(right))
  self.assertTrue(all((a in 'abc')==(b in 'pqr') for a,b in c))
 def test_singletons_identity(self):
  self.assertEqual(joint(list('ab'),list('xy'),[{'indices':[0]},{'indices':[1]}],random.Random(2)),Counter({('a','x'):1,('b','y'):1}))
 def test_pooled_group_equivalence(self):
  windows=[{'segment_id':'x','group_id':'a'},{'segment_id':'y','group_id':'a'}];a=list('abcxyz');b=list('pqruvw')
  self.assertEqual(joint(a,b,groups(windows,'GROUP'),random.Random(4)),joint(a,b,groups(windows,'POOLED'),random.Random(4)))
 def test_shared_permutation_relabeling(self):
  g=[{'indices':[0,1,2,3]}];a=list('aabb');b=list('xyxy');c=joint(a,b,g,seeded('scope',1));d=joint([x.upper() for x in a],[x.upper() for x in b],g,seeded('scope',1));self.assertEqual({(x.upper(),y.upper()):n for (x,y),n in c.items()},dict(d));self.assertAlmostEqual(mutual_information(c),mutual_information(d))
 def test_reference_difference_identity(self):
  raw=.4;ref1=.15;ref2=.2;self.assertAlmostEqual((raw-ref2)-(raw-ref1),ref1-ref2)
 def test_group_summary_unknown(self):
  self.assertEqual(group_summary([{'indices':[0,1]},{'indices':[2]}])['size_distribution'],{1:1,2:1})
  with self.assertRaises(ValueError):groups([],'unknown')
if __name__=='__main__':unittest.main()
