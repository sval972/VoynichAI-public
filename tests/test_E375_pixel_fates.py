import unittest,copy
from tools.E375_pixel_fates import compare,foreground_index
def rec(major=range(12),extra=None):
    ps=list(major);es=[dict(component_index=0,owner=0,component=dict(area=len(ps),pixels=ps,bbox=[min(ps),0,max(ps)+1,1]))]
    if extra:es+=extra
    return dict(band_size=[30,1],all_global_components=es)
def piece(p,owner):return dict(component_index=1,owner=owner,component=dict(area=1,pixels=[p],bbox=[p,0,p+1,1]))
class FateFixtures(unittest.TestCase):
    def test_absent(self):self.assertEqual(compare(rec(range(13)),rec(),0)['fate_counts']['absent'],1)
    def test_detached(self):self.assertEqual(compare(rec(range(13)),rec(extra=[piece(12,0)]),0)['fate_counts']['present_same_owner_other_component'],1)
    def test_other_owner(self):self.assertEqual(compare(rec(range(13)),rec(extra=[piece(12,1)]),0)['fate_counts']['present_other_owner'],1)
    def test_unknown_owner(self):self.assertEqual(compare(rec(range(13)),rec(extra=[piece(12,None)]),0)['fate_counts']['present_unknown_owner'],1)
    def test_overlap(self):
        with self.assertRaises(ValueError):foreground_index(rec(extra=[piece(0,0)]))
    def test_duplicate(self):
        r=rec();r['all_global_components'][0]['component']['pixels'][-1]=0
        with self.assertRaises(ValueError):foreground_index(r)
    def test_outside(self):
        r=rec();r['all_global_components'][0]['component']['pixels'][-1]=30
        with self.assertRaises(ValueError):foreground_index(r)
    def test_query_only(self):self.assertEqual(compare(rec(),rec(range(13)),0)['query_only_pixels'],[12])
    def test_dimensions(self):
        r=compare(rec(range(15)),rec(),0);self.assertEqual(r['absolute_relative_dimension_changes'],[[1,5],[0,1]]);self.assertTrue(r['extent_shift_at_least_one_fifth'])
    def test_geometry_and_major(self):
        q=rec();q['band_size']=[31,1]
        with self.assertRaises(ValueError):compare(rec(),q,0)
        with self.assertRaises(ValueError):compare(rec(),rec(),3)
        q=rec();q['all_global_components'][0]['component']['bbox'][2]=11
        with self.assertRaises(ValueError):foreground_index(q)
