import unittest,math
from src.statistics.segment_character_prior import fit,Prior
from src.statistics.word_score_decomposition import decompose

class Tests(unittest.TestCase):
    def test_sum(self):
        p=Prior(fit(['ab cd','ab ef'],5))
        for order in [0,2,5]:
            r=decompose(p,['ab','cd'],order);s=p.score('ab cd',order)
            self.assertAlmostEqual(sum(x['log_probability'] for x in r),s['log_probability'])
            self.assertEqual(sum(x['events'] for x in r),s['events'])
    def test_single_word_end(self):
        p=Prior(fit(['a'],2));r=decompose(p,['a'],2)
        self.assertEqual(r[0]['events'],2);self.assertEqual(r[0]['support']['SEEN_CONTEXT_AND_EVENT'],2)
    def test_unseen(self):
        p=Prior(fit(['ab'],2));r=decompose(p,['??'],2)
        self.assertEqual(r[0]['support']['SEEN_CONTEXT_UNSEEN_EVENT'],1)
        self.assertEqual(r[0]['support']['UNSEEN_CONTEXT'],2)
    def test_future_context(self):
        p=Prior(fit(['a b','b b'],2));a=decompose(p,['a','b'],2);b=decompose(p,['c','b'],2)
        self.assertNotEqual(a[1]['log_probability'],b[1]['log_probability'])
    def test_support_partition(self):
        p=Prior(fit(['a b'],5))
        for r in decompose(p,['c','b'],5):self.assertEqual(sum(r['support'].values()),r['events'])
    def test_invalid(self):
        p=Prior(fit(['a b'],2))
        for words in [[],[''],['a b'],[1]]:
            with self.assertRaises(ValueError):decompose(p,words,2)
        with self.assertRaises(ValueError):decompose(p,['a'],True)

if __name__=='__main__':unittest.main()
