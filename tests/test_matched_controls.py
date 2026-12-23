import unittest
from collections import Counter
from src.statistics.matched_controls import *

class MatchedControlsTests(unittest.TestCase):
    def test_nontraining_gate(self):
        with self.assertRaises(ValueError):training_views([{'split':'test'}])
        with self.assertRaises(ValueError):training_views([{'split':'validation'}])
        with self.assertRaises(ValueError):training_views([{'split':'train','source_id':'unknown'}])
    def test_segment_boundaries_and_counts(self):
        c=gram_counts(['abc','def'])
        self.assertEqual([sum(x.values()) for x in c],[6,4,2])
        self.assertNotIn('cd',c[1]);self.assertEqual(c[2],Counter(['abc','def']))
        p=profile_counts(c);self.assertEqual(p['h2_paired_context'],0)
    def test_window_positions_uniform_enumeration(self):
        p=WindowPool(['ab','abcd','xyza'],3)
        self.assertEqual(p.size,4)
        self.assertEqual([p.at(i) for i in range(4)],[('abc',(1,0)),('bcd',(1,1)),('xyz',(2,0)),('yza',(2,1))])
        with self.assertRaises(IndexError):p.at(4)
    def test_occurrences_not_types(self):
        pools=occurrence_pools([['aaaa','ab']])
        self.assertEqual(pools[1],['aa','aa','aa','ab'])
        sampled=rarefy(pools,1,random.Random(1));self.assertEqual([len(p) for p in sampled],[1,1,1])
        with self.assertRaises(ValueError):rarefy(pools,5,random.Random(1))
    def test_empty_fields_and_combining_units(self):
        self.assertEqual(token_lines([' a  b ']),[['a','b']])
        p=token_profile(['a\u0304','a\u0304','b','c'])
        self.assertEqual(p['mean_length'],1.5);self.assertEqual(p['type_token_ratio'],.75)
        self.assertAlmostEqual(p['collision_probability'],1/6)
    def test_expansion_reversible_with_reserved_symbols(self):
        original=['a\u0304  b','\U000f0000x']
        encoded,marker=expand(original)
        self.assertEqual(marker,'\U000f0001')
        self.assertEqual(decode_expansion(encoded,marker),original)
        self.assertEqual([len(t) for line in token_lines(encoded) for t in line],[4,2,4])
        with self.assertRaises(ValueError):decode_expansion(['abc'],marker)
    def test_full_sampling_budgets_bijection_and_determinism(self):
        segments=['abac abba baca caba '*20]*5
        a=sample_panels(segments,'test',0);b=sample_panels(bijection(segments),'test',0)
        self.assertEqual(a,b);self.assertEqual(a,sample_panels(segments,'test',0))
        self.assertNotEqual(a,sample_panels(segments,'test',1))
        self.assertEqual([(r['N1'],r['N2'],r['N3']) for r in a if r['panel']=='windows'],[(512,496,480),(2048,1984,1920)])
        self.assertEqual([(r['N1'],r['N2'],r['N3']) for r in a if r['panel']=='within_token'],[(128,128,128),(512,512,512)])
        self.assertEqual(a[-1]['token_count'],256)
    def test_constructions_preserve_template_and_seed(self):
        lines=[['ab','ba','aaaa','b'],['abab','a','bb','a']]
        for kind in ['iid','markov','copy_mutate']:
            made=construct(lines,kind,22)
            self.assertEqual(made,construct(lines,kind,22))
            self.assertEqual([[len(t) for t in line] for line in made],[[len(t) for t in line] for line in lines])
            self.assertTrue(set(''.join(t for line in made for t in line))<={'a','b'})
        with self.assertRaises(ValueError):construct(lines,'unknown',1)

if __name__=='__main__':unittest.main()
