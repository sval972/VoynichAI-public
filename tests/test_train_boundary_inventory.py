import unittest
from fractions import Fraction
from itertools import permutations
from src.statistics.train_boundary_inventory import preferences, line_measurement, summarize, analyze
from src.statistics.word_inventory_null import decode_moments

class TestTrainBoundaryInventory(unittest.TestCase):
    def test_empty_preferences(self): self.assertEqual(preferences([[]]), [])
    def test_empty_word_rejected(self):
        with self.assertRaises(ValueError): preferences([[[]]])
    def test_bad_unit_rejected(self):
        with self.assertRaises(ValueError): preferences([[['']]])
    def test_single_unit_neutral(self):
        self.assertEqual(preferences([[['x']]])[0]['classification'],0)
    def test_directional(self):
        p={x['unit']:x['classification'] for x in preferences([[list('ab')]*3])}
        self.assertEqual(p, {'a':1,'b':2})
    def test_equal_ratio_neutral(self):
        p={x['unit']:x['classification'] for x in preferences([[list('xy'),list('xy'),list('zx')]])}
        self.assertEqual(p['x'],0)
    def test_composite_unit_stays_whole(self):
        p=preferences([[['A1','B2']]])
        self.assertEqual([r['unit'] for r in p],['A1','B2'])
    def test_empty_line(self):
        r=line_measurement([],{}); self.assertEqual(r['boundaries'],0)
        self.assertEqual(decode_moments(r['fixed_edge'])['mean'],0)
    def test_one_word(self):
        r=line_measurement([['a','b']],{'a':1,'b':2})
        self.assertEqual(r['observed'],0); self.assertEqual(decode_moments(r['fixed_edge'])['mean'],0)
    def test_two_word_fixed(self):
        r=line_measurement([['a','b'],['a','b']],{'a':1,'b':2})
        self.assertEqual(decode_moments(r['fixed_edge']),dict(mean=Fraction(1),second_moment=Fraction(1),variance=Fraction(0)))
    def test_no_cross_line_edge(self):
        r=line_measurement([['a','b']],{'a':1,'b':2})
        self.assertEqual(summarize([r,r])['boundaries'],0)
    def test_exact_small_permutations(self):
        words=[list('ab'),list('bc'),list('ca'),list('ac')]; classes={'a':1,'b':2,'c':0}
        base=line_measurement(words,classes)
        scores=[line_measurement(p,classes)['observed'] for p in permutations(words)]
        m=Fraction(sum(scores),len(scores)); s=Fraction(sum(v*v for v in scores),len(scores))
        self.assertEqual(decode_moments(base['free']),dict(mean=m,second_moment=s,variance=s-m*m))
    def test_class_permutation_invariant(self):
        words=[list('ab'),list('ab'),list('bc')]
        for perm in permutations(words): self.assertEqual(preferences([words]),preferences([perm]))
    def test_information_and_origin(self):
        r=analyze([dict(source_record_index=17,locus_id='fiction',folio_group='g',page='gr',words=[list('ab')]*3)])
        self.assertEqual(r['lines'][0]['source_record_index'],17)
        self.assertEqual(r['summary']['observed'],2)
        self.assertEqual(r['boundary_information']['counts'],[[2]])
        self.assertEqual(r['boundary_information']['terms']['total'],0)
    def test_no_empty_dataset(self):
        with self.assertRaises(ValueError): analyze([])

if __name__=='__main__': unittest.main()
