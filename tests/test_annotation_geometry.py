import unittest
from fractions import Fraction as F
from src.imaging.annotation_geometry import annotation_box,area,intersection,contained,display_box,components,audit_geometry,select_geometry_review

def record(i,x,y,w,h):return dict(line_id=str(i),attributes=dict(HPOS=str(x),VPOS=str(y),WIDTH=str(w),HEIGHT=str(h)))
class AnnotationGeometryTests(unittest.TestCase):
 def test_exact_decimal(self):self.assertEqual(annotation_box(record(0,'.1','2.5','.2',3)['attributes']),(F(1,10),F(5,2),F(3,10),F(11,2)))
 def test_nonpositive_rejected(self):
  for w in [0,-1]:
   with self.assertRaises(ValueError):annotation_box(record(0,0,0,w,2)['attributes'])
 def test_nan_rejected(self):
  with self.assertRaises(ValueError):annotation_box(record(0,'NaN',0,1,2)['attributes'])
 def test_raw_strings_required(self):
  a=record(0,0,0,1,2)['attributes'];a['HPOS']=.1
  with self.assertRaises(ValueError):annotation_box(a)
 def test_touch_not_overlap(self):self.assertIsNone(intersection((0,0,10,10),(10,0,20,10)))
 def test_exact_overlap(self):self.assertEqual(area(intersection((0,0,F(3,2),1),(1,0,2,1))),F(1,2))
 def test_containment_edges(self):self.assertTrue(contained((0,0,10,8),(10,8)));self.assertFalse(contained((-1,0,10,8),(10,8)))
 def test_clipped_display_floor_ceil(self):
  r=display_box((F(-1,2),F(1,2),F(21,2),F(15,2)),(10,8));self.assertEqual(r['unclipped_integer_box'],[-1,0,11,8]);self.assertEqual(r['clipped_integer_box'],[0,0,10,8]);self.assertTrue(r['clipping_applied'])
 def test_outside_display_empty(self):self.assertTrue(display_box((20,0,30,8),(10,8))['empty_display'])
 def test_components_and_isolates(self):self.assertEqual(components(5,[(0,1),(1,2)]),[[0,1,2],[3],[4]])
 def test_pair_sum_not_union(self):
  a=audit_geometry([record(i,0,0,10,10) for i in range(3)],(10,10));self.assertEqual(a['lines'][0]['pairwise_area_sum_fraction'],'200');self.assertEqual(a['lines'][0]['overlap_degree'],2)
 def test_invalid_retained(self):
  a=audit_geometry([record(0,0,0,0,10),record(1,0,0,10,10)],(10,10));self.assertFalse(a['lines'][0]['valid']);self.assertFalse(a['pairs'][0]['defined'])
 def test_selection_union_stable(self):
  a=audit_geometry([record(i,i,0,10,10) for i in range(6)],(10,10));s=select_geometry_review(a);self.assertEqual(s['first'],[0,1,2,3]);self.assertEqual(s['invalid_or_outside'],[1,2,3,4]);self.assertEqual(s['selected'],sorted(set(s['first']+s['largest_overlap']+s['invalid_or_outside'])))

class HeaderGeometryTests(unittest.TestCase):
 def test_namespaced_geometry(self):
  from src.imaging.annotation_geometry import alto_geometry_header
  r=alto_geometry_header(b'<alto xmlns="urn:test"><MeasurementUnit> pixel </MeasurementUnit><Page WIDTH="100" HEIGHT="80"/></alto>')
  self.assertEqual(r['measurement_units_raw'],[' pixel ']);self.assertEqual(r['pages'],[{'WIDTH':'100','HEIGHT':'80'}])
 def test_dtd_rejected(self):
  from src.imaging.annotation_geometry import alto_geometry_header
  with self.assertRaises(ValueError):alto_geometry_header(b'<!DOCTYPE x [<!ENTITY a SYSTEM "file:///secret">]><x>&a;</x>')
if __name__=='__main__':unittest.main()
