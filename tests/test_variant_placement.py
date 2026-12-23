import unittest,random,math
from collections import Counter
from src.statistics.variant_placement import cells,pair_indices,support,assignment,counts,quantile,summarize
from src.statistics.edge_coupling import mutual_information

def row(i,f,d='word',p='page1'):return {'record_id':str(i),'facs':f,'dipl':d,'page_event_path':p}
class VariantPlacementTests(unittest.TestCase):
 def test_word_and_page_grouping(self):
  rs=[row(0,'ab',p='event1'),row(1,'ac',p='event2'),row(2,'ad',p='event1')]
  self.assertEqual(len(cells(rs,'W')),1);self.assertEqual(sorted(len(c['indices']) for c in cells(rs,'WP')),[1,2])
 def test_internal_variants_not_endpoint_mutable(self):
  c=cells([row(0,'abc'),row(1,'axc')],'W')[0];self.assertTrue(c['mutable']);self.assertFalse(c['endpoint_mutable'])
 def test_relevant_endpoint_support(self):
  rs=[row(0,'ax','a'),row(1,'bx','a'),row(2,'cd','b'),row(3,'cd','b')];cs=cells(rs,'W')
  s=support(cs,[(0,2),(2,1)]);self.assertEqual(s['affected_pairs'],1);self.assertFalse(s['pass'])
 def test_deterministic_whole_word_assignment(self):
  rs=[row(0,'ab'),row(1,'cd'),row(2,'ef'),row(3,'z','other')];cs=cells(rs,'W')
  a,s=assignment(cs,4,random.Random(7));b,t=assignment(cs,4,random.Random(7));self.assertEqual((a,s),(b,t));self.assertEqual(a[3],3);self.assertEqual(sorted(a[:3]),[0,1,2]);self.assertEqual(Counter(rs[i]['facs'] for i in a),Counter(r['facs'] for r in rs))
 def test_cell_membership_preserved(self):
  rs=[row(0,'ab','A'),row(1,'cd','A'),row(2,'ef','B'),row(3,'gh','B')];cs=cells(rs,'W');a,_=assignment(cs,4,random.Random(42))
  for i,j in enumerate(a):self.assertEqual(rs[i]['dipl'],rs[j]['dipl'])
 def test_immutable_cells_consume_no_rng(self):
  rs=[row(0,'a'),row(1,'a')];rng=random.Random(8);before=rng.getstate();a,s=assignment(cells(rs,'W'),2,rng);self.assertEqual(a,[0,1]);self.assertEqual(s,[]);self.assertEqual(before,rng.getstate())
 def test_runs_have_no_cross_boundary_pairs(self):
  rs=[row(i,'ab') for i in range(4)];runs=[{'record_ids':['0','1']},{'record_ids':['2']},{'record_ids':['3']}]
  self.assertEqual(pair_indices(rs,runs),[(0,1)]);self.assertEqual(pair_indices(rs,[]),[])
 def test_identity_and_joint_endpoint_dependency(self):
  f=['ab','cd','ef'];pairs=[(0,1),(1,2)];self.assertEqual(counts(f,pairs),Counter({('b','c'):1,('d','e'):1}))
  self.assertEqual(counts(f,pairs,[2,1,0]),Counter({('f','c'):1,('d','a'):1}));self.assertAlmostEqual(mutual_information(counts(f,pairs)),1)
 def test_quantile_and_reference_summary(self):
  self.assertEqual(quantile([3,1,2,4],.5),2.5);self.assertEqual(quantile([1,4],.25),1.75)
  s=summarize([1,2,3],4,.5);self.assertEqual(s['mean_raw_mi'],2);self.assertEqual(s['sd_raw_mi'],1);self.assertEqual(s['observed_minus_mean'],2)
 def test_unknown_scheme_empty_groups(self):
  with self.assertRaises(ValueError):cells([],'X')
  self.assertEqual(cells([],'W'),[]);self.assertFalse(support([],[])['pass'])
if __name__=='__main__':unittest.main()
