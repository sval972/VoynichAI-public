import unittest,math
from src.statistics.attack_kernel_audit import reference_lm,triples,mappings,neighbors,score,extract
class AuditTests(unittest.TestCase):
 def test_uniform(self):
  a,p=reference_lm('');self.assertEqual((a,p),([] ,{}))
 def test_single(self):
  a,p=reference_lm('aaaa');self.assertEqual(a,['a']);self.assertEqual(p[(0,0,0)],1)
 def test_rows(self):
  a,p=reference_lm('abcabcabc');self.assertTrue(all(abs(sum(v for (x,y,z),v in p.items() if x==i and y==j)-1)<1e-9 for i in range(3) for j in range(3)))
 def test_triples_delete(self):self.assertEqual(triples([[0,9,1,2]],{0:0,1:1,2:2},0),[(0,1,2)])
 def test_triples_gap(self):self.assertEqual(triples([[0,9,1,2]],{0:0,1:1,2:2},0,False),[])
 def test_no_crossing(self):self.assertEqual(triples([[0,1],[1,2]],{0:0,1:1,2:2},0),[])
 def test_parity(self):self.assertEqual(triples([[0,1,0],[1,0,1]],{0:0,1:1},1),[(1,0,1)])
 def test_capacity(self):self.assertEqual(len(mappings(3,3)),6);self.assertEqual(len(mappings(2,3)),6);self.assertEqual(len(mappings(4,3)),54)
 def test_neighbors(self):self.assertEqual(len(neighbors((0,1,2),3)),3)
 def test_score(self):self.assertEqual(score([(0,1,0)],(0,1),{(0,1,0):.25}),-2)
 def test_extraction_reject(self):
  with self.assertRaises(AssertionError):extract('def class_arrays(): return 0')
