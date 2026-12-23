import unittest
from fractions import Fraction as F
from tools.E374_template_shapes import normalize,replicate,scores,decide,extract_templates
class ShapeFixtures(unittest.TestCase):
    def test_pixel_square(self):self.assertEqual(normalize([(8,9)],2),frozenset(range(4)))
    def test_aspect_ratio(self):self.assertEqual(normalize([(0,0),(1,0)],4),frozenset(range(8)))
    def test_translation(self):self.assertEqual(normalize([(0,0),(2,1)],7),normalize([(-12,11),(-10,12)],7))
    def test_replication(self):
        p=[(0,0),(2,1),(3,3)]
        for g in (3,7,16):
            for s in (2,3):self.assertEqual(normalize(p,g),normalize(replicate(p,s),g))
    def test_orientation(self):self.assertNotEqual(normalize([(0,0),(1,0),(0,1)],8),normalize([(0,0),(1,0),(1,1)],8))
    def test_blank(self):self.assertEqual(normalize([],32),frozenset());self.assertTrue(decide(scores(frozenset(),{'a':frozenset({1}),'b':frozenset({2})}),False)['refused'])
    def test_duplicate_and_invalid(self):
        for p in ([(0,0),(0,0)],[(1.,0)],[(True,0)]):
            with self.assertRaises(ValueError):normalize(p,8)
        with self.assertRaises(ValueError):normalize([(0,0)],0)
    def test_exact_scores(self):self.assertEqual(scores(frozenset({1,2}),{'a':frozenset({2,3}),'b':frozenset({1,2})}),{'a':F(1,3),'b':F(1)})
    def test_tie_alias(self):self.assertTrue(decide({'a':F(1),'alias':F(1)})['refused']);self.assertEqual(decide({'a':F(1),'alias':F(1)})['top_labels'],['a','alias'])
    def test_boundaries(self):
        self.assertEqual(decide({'a':F(4,5),'b':F(7,10)})['accepted_label'],'a');self.assertTrue(decide({'a':F(4,5),'b':F(71,100)})['refused']);self.assertTrue(decide({'a':F(79,100),'b':F(1,2)})['refused'])
    def test_single_or_invalid_score(self):
        for d in ({'a':F(1)},{'a':F(1),'b':1.0},{'a':F(2),'b':F(0)}):
            with self.assertRaises(ValueError):decide(d)
    def test_source_membership(self):
        rec=dict(connectivity=8,band_size=[20,20],all_global_components=[dict(owner=0,component=dict(area=12,pixels=list(range(12))))]);self.assertEqual(len(extract_templates(rec,[dict(id='key_a')])['a']),12)
        rec['all_global_components'][0]['component']['pixels'][-1]=400
        with self.assertRaises(ValueError):extract_templates(rec,[dict(id='key_a')])
