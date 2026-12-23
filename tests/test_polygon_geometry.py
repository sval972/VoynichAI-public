import unittest
from fractions import Fraction as F
import numpy as np
from src.imaging.polygon_geometry import parse_points,validate_polygon,polygon_area,polygon_mask,closed_point_inside,within_box,overlap_pixels,work_estimate
class PolygonGeometryTests(unittest.TestCase):
 def square(self):return [(F(0),F(0)),(F(4),F(0)),(F(4),F(4)),(F(0),F(4))]
 def test_pair_syntax(self):
  p,s=parse_points('0,0 .5,0 1,2');self.assertEqual(p[1],(F(1,2),F(0)));self.assertEqual(s,'whitespace x,y pairs')
 def test_alternating_syntax(self):self.assertEqual(parse_points('0 0 .5 0 1 2')[0],[(F(0),F(0)),(F(1,2),F(0)),(F(1),F(2))])
 def test_mixed_rejected(self):
  for s in ['0,0 1 2','0 0 1','NaN,0 1,1']:
   with self.assertRaises(ValueError):parse_points(s)
 def test_exact_area(self):self.assertEqual(polygon_area([(F(0),F(0)),(F(3,2),F(0)),(F(0),F(1))]),F(3,4))
 def test_closing_repeat_preserved_record(self):
  p=self.square();clean,meta=validate_polygon(p+[p[0]]);self.assertEqual(clean,p);self.assertEqual(meta['zero_or_closing_vertex_indices_omitted_for_geometry'],[4]);self.assertEqual(meta['raw_vertices'],5)
 def test_self_crossing_rejected(self):
  with self.assertRaises(ValueError):validate_polygon([(F(0),F(0)),(F(4),F(4)),(F(0),F(3)),(F(5),F(0))])
 def test_degenerate_rejected(self):
  with self.assertRaises(ValueError):validate_polygon([(F(0),F(0)),(F(1),F(0)),(F(2),F(0))])
 def test_square_mask(self):self.assertEqual(int(polygon_mask(self.square(),(0,0,4,4)).sum()),16)
 def test_boundary_half_open(self):
  p=[(F(1,2),F(0)),(F(3,2),F(0)),(F(3,2),F(2)),(F(1,2),F(2))];m=polygon_mask(p,(0,0,2,2));np.testing.assert_array_equal(m,np.array([[True,False],[True,False]]))
 def test_concave_mask(self):
  p=[(F(x),F(y)) for x,y in [(0,0),(4,0),(4,1),(1,1),(1,4),(0,4)]];self.assertEqual(int(polygon_mask(p,(0,0,4,4)).sum()),7)
 def test_triangle_ties(self):
  p=[(F(0),F(0)),(F(4),F(0)),(F(0),F(4))];self.assertEqual(int(polygon_mask(p,(0,0,4,4)).sum()),6)
 def test_closed_baseline_boundary(self):self.assertTrue(closed_point_inside((F(4),F(2)),self.square()));self.assertFalse(closed_point_inside((F(5),F(2)),self.square()))
 def test_containment(self):self.assertTrue(within_box(self.square(),(0,0,4,4)));self.assertFalse(within_box(self.square(),(1,0,4,4)))
 def test_overlap_source_coordinates(self):
  a=np.ones((2,4),dtype=bool);b=np.ones((2,4),dtype=bool);self.assertEqual(overlap_pixels(a,(0,0,4,2),b,(3,1,7,3)),1)
 def test_work_estimate(self):self.assertEqual(work_estimate([self.square()],[(0,0,4,4)]),dict(edge_checks=16,bbox_pixels=16,pair_checks=6))
if __name__=='__main__':unittest.main()