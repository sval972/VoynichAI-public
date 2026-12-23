import unittest
from tools.E376_joint_lexical_constraints import pattern,extend,solve
class LexicalFixtures(unittest.TestCase):
    def test_ordered_pattern(self):self.assertEqual(pattern('abbc'),(0,1,1,2));self.assertNotEqual(pattern('abbc'),pattern('abcb'))
    def test_injective(self):self.assertIsNone(extend('ab','xx',{}));self.assertEqual(extend('aba','xyx',{}),{'a':'x','b':'y'})
    def test_cross_word_conflict(self):self.assertEqual(solve(['a','b'],['x'])['solution_count_found'],0)
    def test_unicode_distinct(self):self.assertNotEqual(pattern('מם'),pattern('ממ'));self.assertEqual(solve(['אא'],['ää','öä'])['solution_count_found'],1)
    def test_oov(self):r=solve(['aa'],['xy']);self.assertEqual(r['status'],'COMPLETE');self.assertTrue(r['no_match_only_if_complete'])
    def test_dictionary_dedup(self):self.assertEqual(solve(['a'],['x','x'])['dictionary_types'],1)
    def test_unused_not_completed(self):self.assertEqual(solve(['a'],['x','y'])['partial_keys'],[[['a','x']],[['a','y']]])
    def test_query_permutation(self):self.assertEqual(solve(['ab','aa'],['xy','xx'])['partial_keys'],solve(['aa','ab'],['xy','xx'])['partial_keys'])
    def test_all_ties_kept(self):self.assertEqual(solve(['ab'],['xy','yx'])['solution_count_found'],2)
    def test_solution_cap(self):r=solve(['a'],['x','y'],solution_cap=1);self.assertEqual(r['status'],'CENSORED');self.assertEqual(r['solution_count_found'],1);self.assertFalse(r['no_match_only_if_complete'])
    def test_node_cap_no_solution(self):r=solve(['a','b'],['x','y'],node_cap=1);self.assertEqual(r['status'],'CENSORED');self.assertEqual(r['solution_count_found'],0);self.assertFalse(r['no_match_only_if_complete'])
    def test_node_cap_partial(self):r=solve(['a'],['x','y'],node_cap=2);self.assertEqual(r['status'],'CENSORED');self.assertEqual(r['solution_count_found'],1)
    def test_invalid_queries(self):
        for q in ([],['a','a'],[''],['a',1]):
            with self.assertRaises(ValueError):solve(q,['x'])
    def test_invalid_words_maps_caps(self):
        for w in ([''],[1]):
            with self.assertRaises(ValueError):solve(['a'],w)
        with self.assertRaises(ValueError):solve(['a'],['x'],solution_cap=0)
        with self.assertRaises(ValueError):extend('a','x',{'a':'x','b':'x'})
