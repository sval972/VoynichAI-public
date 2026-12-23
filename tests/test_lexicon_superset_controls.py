import unittest
from src.statistics.lexicon_superset_controls import variants


class SupersetControlTests(unittest.TestCase):
    def test_nested(self):
        r=variants(['a','b'],['b','c','d','e'],'a')
        for a,b in zip(r[:4],r[1:5]):self.assertLessEqual(set(a['vocabulary']),set(b['vocabulary']))
        self.assertEqual(r[4]['vocabulary'],['a','b','c','d','e'])
    def test_order_and_duplicate_invariance(self):self.assertEqual(variants(['b','a','a'],['d','c','b'],'a'),variants(['a','b'],['b','c','d','d'],'a'))
    def test_omission_even_when_external(self):self.assertNotIn('a',variants(['a'],['a','b'],'a')[5]['vocabulary'])
    def test_no_extra(self):self.assertEqual([r['vocabulary'] for r in variants(['a'],['a'],'a')[:5]],[['a']]*5)
    def test_external_not_repaired(self):self.assertEqual(variants(['á'],['a\u0301','a'],'á')[6]['vocabulary'],['a','a\u0301'])
    def test_invalid(self):
        for a,b,c in [([''],['a'],''),(['a'],[1],'a'),(['a'],['b'],'c')]:
            with self.assertRaises(ValueError):variants(a,b,c)


if __name__=='__main__':unittest.main()
