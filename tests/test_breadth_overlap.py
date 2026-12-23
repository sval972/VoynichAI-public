import unittest
from src.statistics.breadth_overlap import balanced,overlap
class BreadthTests(unittest.TestCase):
 def rows(self,g,n):return [dict(group=g,token_id=g+str(i),target=str(i)) for i in range(n)]
 def test_roundrobin(self):
  rows=self.rows('a',3)+self.rows('b',1)+self.rows('c',4);chosen,c,r=balanced(rows,6);self.assertEqual([x['token_id'] for x in chosen],['a0','a1','a2','b0','c0','c1']);self.assertEqual(c,dict(a=3,b=1,c=2));self.assertEqual(r,3)
 def test_uniqueness(self):
  with self.assertRaises(AssertionError):balanced(self.rows('a',2)*2,3)
 def test_budget(self):
  with self.assertRaises(AssertionError):balanced(self.rows('a',2),3)
 def test_union(self):
  rr=self.rows('a',5);windows,ids=overlap([rr],[rr],3);self.assertEqual(len(windows),3);self.assertEqual(len(ids),5);self.assertTrue(all(w['match'] for w in windows))
 def test_boundary(self):
  rr=self.rows('a',4);windows,ids=overlap([rr[:2],rr[2:]],[rr],3);self.assertEqual(len(windows),2);self.assertFalse(ids)
 def test_first_witness(self):
  rr=self.rows('a',3);w,_=overlap([rr,rr],[rr],3);self.assertEqual(w[0]['first_fit_witness']['segment'],0)
if __name__=='__main__':unittest.main()
