from fractions import Fraction
import math
import unittest

from tools import E1338 as s


class HistoricalReuseControlTests(unittest.TestCase):
    def test_heldout_counts_agree_and_escape_retains_probability(self):
        rows = [dict(fold=f,words=['ab','ba'] if f<4 else ['q','aq']) for f in range(5)]
        a,b = [s.train(rows,audit) for audit in (False,True)]
        self.assertEqual(a,b)
        model = a[-1]
        p = sum(s.exact_mass([w],'a',model) for w in 'ab')
        unseen = s.exact_mass(['q'],'a',model)
        self.assertEqual(p+(s.SCALARS-2)*unseen,1)
        for w in ('aba','aqq','q'):
            self.assertAlmostEqual(math.exp(s.word_log(w,'a',model,True)),float(s.exact_mass([w],'a',model)))

    def test_prefix_bins_use_exact_comparison_at_threshold(self):
        self.assertEqual(s.cell_key(4,8,.01,lambda:Fraction(1,100)),(4,3,2))
        self.assertEqual(s.cell_key(4,1,.01,lambda:Fraction(99999,10000000)),(4,1,1))
        self.assertEqual(s.cell_key(4,1,0.,None),(4,1,0))

    def test_support_is_common_to_all_readings(self):
        cells = {v:{(3,1,0):[('f1',)]*5,(4,2,1):[('f1',)]*5} for v in s.VIEWS}
        cells[s.VIEWS[0]][(4,2,1)].pop()
        keys,support = s.common_support(cells)
        self.assertEqual(keys,[(3,1,0)])
        self.assertTrue(all(not v['passes'] for v in support.values()))


if __name__=='__main__':
    unittest.main()
