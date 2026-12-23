from itertools import product
import math
import unittest

from tools import E1337 as s


class SharedLineRateTests(unittest.TestCase):
    def test_direct_and_sequential_mixtures_normalize(self):
        for audit in (False,True):
            totals = {k:0. for k in s.CONTRASTS}
            for words in product('ab',repeat=4):
                result,_ = s.score_words(words,[-math.log(2)]*4,audit)
                for key,v in result.items():
                    totals[key] += .5**4*2**v
            self.assertAlmostEqual(totals['shared_minus_base'],1.,places=13)
            self.assertAlmostEqual(totals['redraw_minus_base'],1.,places=13)

    def test_persistence_changes_multi_opportunity_predictions_only(self):
        data = [(['a','a'],[-4.,-4.],1),(['a','a','a'],[-4.,-4.,-4.],2)]
        for words,logs,n in data:
            a,b = [s.score_words(words,logs,mode) for mode in (False,True)]
            s.base.near(list(a),list(b))
            self.assertEqual(a[1],n)
            if n==1:
                self.assertAlmostEqual(a[0]['shared_minus_redraw'],0.)
            else:
                self.assertGreater(a[0]['shared_minus_redraw'],0.)

    def test_support_counts_repeated_lengths_not_repeated_spellings(self):
        r = dict(line='a a b c ab',group='f1')
        self.assertEqual(s.support_for([r]),dict(lines=1,groups=1,passes=False))


if __name__=='__main__':
    unittest.main()
