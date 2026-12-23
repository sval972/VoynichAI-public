import unittest
from src.statistics.boundary_component_inventory import BoundaryComponentInventory as B
class BoundaryTests(unittest.TestCase):
    def test_cross(self):r=B({'ab':['x']}).analyze(['a','b']);self.assertEqual((r['boundary_respecting_paths'],r['gap_spanning_paths'],r['minimum_recorded_gaps_spanned']),(0,1,1))
    def test_zero_minimum(self):r=B({'a':['x'],'b':['y'],'ab':['z']}).analyze(['a','b']);self.assertEqual((r['boundary_respecting_paths'],r['gap_spanning_paths'],r['minimum_recorded_gaps_spanned']),(1,2,0))
    def test_two_cuts(self):self.assertEqual(B({'abc':['x']}).analyze(['a','b','c'])['minimum_recorded_gaps_spanned'],2)
    def test_labels_count(self):self.assertEqual(B({'ab':['x','y']}).analyze(['a','b'])['gap_spanning_paths'],2)
    def test_duplicate_labels(self):self.assertEqual(B({'ab':['x','x']}).analyze(['a','b'])['gap_spanning_paths'],1)
    def test_unsupported(self):r=B({'ab':['x']}).analyze(['ab','c']);self.assertEqual(r['gap_spanning_paths'],0);self.assertIsNone(r['one_minimum_gap_spanning_glyph_partition'])
    def test_no_gap(self):r=B({'ab':['x']}).analyze(['ab']);self.assertEqual(r['recorded_word_cuts'],[]);self.assertEqual(r['boundary_respecting_paths'],r['gap_spanning_paths'])
    def test_preserve(self):t=['a','b'];r=B({'ab':['x']}).analyze(t);self.assertEqual(r['original_tokens'],t);self.assertEqual(t,['a','b'])
    def test_forbid_empty_tokens(self):
        for t in ([],[''],['a',''],['a',1],'a'):
            with self.assertRaises(ValueError):B({'a':['x']}).analyze(t)
    def test_max_tokens(self):
        with self.assertRaises(ValueError):B({'a':['x']}).analyze(['a']*513)
    def test_max_length(self):
        with self.assertRaises(ValueError):B({'a':['x']}).analyze(['a'*8193])
    def test_outside(self):self.assertEqual(B({'a':['x']}).analyze(['a','☃'])['outside_character_positions'],[dict(index=1,character='☃')])
    def test_codepoint(self):r=B({'αβ':['x']}).analyze(['α','β']);self.assertEqual(r['minimum_recorded_gaps_spanned'],1)
    def test_tie_partition(self):r=B({'a':['x'],'aa':['y']}).analyze(['aaa']);self.assertEqual([p['end'] for p in r['one_minimum_gap_spanning_glyph_partition']],[1,2,3])
    def test_product(self):r=B({'a':['x','y'],'b':['z']}).analyze(['aa','b']);self.assertEqual(r['boundary_respecting_paths'],4)
    def test_refinement(self):b=B({'ab':['x'],'a':['y'],'b':['z']});self.assertEqual(b.analyze(['ab'])['gap_spanning_paths'],b.analyze(['a','b'])['gap_spanning_paths']);self.assertGreater(b.analyze(['ab'])['boundary_respecting_paths'],b.analyze(['a','b'])['boundary_respecting_paths'])
if __name__=='__main__':unittest.main()
