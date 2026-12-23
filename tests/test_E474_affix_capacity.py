import unittest,itertools
from tools.E474_affix_capacity import options,solve

class AffixTests(unittest.TestCase):
    def test_no_common_affix(self):self.assertEqual(len(options(['ab','cd'])),1)
    def test_prefix_and_suffix(self):
        self.assertIn(dict(prefix='x',suffix='z',prefix_length=1,suffix_length=1,
                           cores=['a','b']),options(['xaz','xbz']))
    def test_nonempty_core(self):
        self.assertTrue(all(o['cores'] and '' not in o['cores'] for o in options(['aaaa','aaa'])))
    def test_shared_values(self):self.assertEqual(solve({'a':['xa','xb'],'b':['ya','yb']})['complete_minimum'],2)
    def test_duplicate_literals(self):self.assertEqual(options(['xa','xa','xb']),options(['xa','xb']))
    def test_censored_not_unique(self):
        r=solve({'a':['xa','xb'],'b':['ya','yb']},1)
        self.assertTrue(r['search_censored']);self.assertIsNone(r['complete_minimum'])
    def test_invalid(self):
        for s in [[],[''],[3]]:
            with self.assertRaises(ValueError):options(s)
    def test_censored_decisive_lower_bound(self):
        r=solve({'a':['x'+str(i) for i in range(33)]},1)
        self.assertTrue(r['search_censored'])
        self.assertEqual(r['capacity_status']['31'],'REFUTED_LOWER_BOUND')
    def test_exhaustive_small_control(self):
        cases=[['a','b'],['xa','xb'],['az','bz'],['xaz','xbz'],['aa','ab']]
        for left,right in itertools.product(cases,repeat=2):
            expected=min(len(set(a['cores'])|set(b['cores'])) for a,b in
                         itertools.product(options(left),options(right)))
            self.assertEqual(solve({'a':left,'b':right})['complete_minimum'],expected)

if __name__=='__main__':unittest.main()
