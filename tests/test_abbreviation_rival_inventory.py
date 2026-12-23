import unittest
from fractions import Fraction as F
from src.statistics.abbreviation_rival_inventory import occurrences,profile,tv,score,counterparts,summarize,ASSIGNMENTS

class AbbreviationTests(unittest.TestCase):
    def test_endpoints(self):
        a=occurrences('f')[0];self.assertEqual((a['left'],a['right'],a['stratum']),('<BOS>','<EOS>','FIRST/START'))
    def test_inner(self):self.assertEqual(occurrences('afa',3)[0]['stratum'],'OTHER/INNER')
    def test_two_motifs(self):self.assertEqual([r['motif'] for r in occurrences('teke')],['te','ke'])
    def test_repeated(self):self.assertEqual([r['start'] for r in occurrences('fafa')],[0,2])
    def test_bench_f(self):self.assertTrue(occurrences('cfh')[0]['benched'])
    def test_bench_p(self):self.assertTrue(occurrences('acph')[0]['benched'])
    def test_incomplete_bench(self):self.assertFalse(occurrences('cf')[0]['benched'])
    def test_ordinary_near_bench(self):self.assertEqual([r['benched'] for r in occurrences('cfhf')],[True,False])
    def test_empty(self):self.assertEqual(occurrences(''),[])
    def test_invalid_word(self):
        for w in ('f?', 'F', 'f.a', None):
            with self.subTest(w=w),self.assertRaises(ValueError):occurrences(w)
    def test_invalid_index(self):
        for i in (-1,'0'):
            with self.subTest(i=i),self.assertRaises(ValueError):occurrences('f',i)
    def test_tv_equal(self):self.assertEqual(tv({'a':2},{'a':7}),0)
    def test_tv_disjoint(self):self.assertEqual(tv({'a':2},{'b':7}),1)
    def test_tv_rational(self):self.assertEqual(tv({'a':1,'b':2},{'a':3,'b':1}),F(5,12))
    def test_missing(self):self.assertIsNone(tv({}, {'a':1}))
    def test_profile_ignores_benches(self):self.assertEqual(profile(occurrences('cfhf'))['f']['right'],{'<EOS>':1})
    def test_one_replacement(self):
        r=counterparts('ff',occurrences('ff'),{'tef':2,'fte':3});self.assertEqual([x['target'] for x in r if x['assignment']=='A'],['tef','fte'])
    def test_inverse(self):self.assertEqual(counterparts('tea',occurrences('tea'),{'fa':3})[0]['target'],'fa')
    def test_target_frequency(self):self.assertEqual(counterparts('fa',occurrences('fa'),{'tea':4})[0]['target_frequency'],4)
    def test_counterparts_bench_ignored(self):self.assertEqual(counterparts('cfh',occurrences('cfh'),{'cteh':2}),[])
    def test_assignment_tie(self):
        rows=sum((occurrences(w) for w in ('fa','pa','tea','kea')),[]);p=profile(rows);self.assertEqual(score(p,ASSIGNMENTS['A'],'right'),score(p,ASSIGNMENTS['B'],'right'))
    def test_tie_fails_prediction(self):
        r=sum((occurrences(w) for w in ('fa','pa','tea','kea')),[]);s=summarize(r,r,[]);self.assertFalse(s['predictions']['A_pooled_token_right_TV_lower'])
    def test_common_support(self):
        r=sum((occurrences(w) for w in ('fa','pa','tea','kea')),[]);self.assertEqual(summarize(r,r,[])['common_support_strata'],['FIRST/START'])
    def test_exception(self):
        s=summarize(occurrences('fe'),occurrences('fe'),[]);self.assertEqual(s['follower_exceptions']['f']['e'],1)

if __name__=='__main__':unittest.main()
