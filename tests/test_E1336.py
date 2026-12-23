from itertools import product
import math
import unittest

from tests import test_E1334 as owned
from tools import E1336 as s


class SameLengthReuseTests(unittest.TestCase):
    def test_complete_word_forecasts_match_enumerated_prefix_conditionals(self):
        f = owned.FixedLengthRepeatTests()
        f.setUp()
        models = [s.prepare(f.snap,f.fit,f.weights,audit,None) for audit in (False,True)]
        words = ['a','ab','b']
        masses = {}
        for candidate in product(('a','b'),('aa','ab','ba','bb'),('a','b')):
            masses[candidate] = math.fsum(p*math.exp(s.role.spelling.score(law,k,' '.join(candidate),4)
                                                     ['conditional_tail_log_probability'])
                                          for p,(law,_,k) in zip((.4,.6),models[0].values(),strict=True))
        for audit,model in zip((False,True),models,strict=True):
            scores = s.base_words(words,model,'2/5',audit)
            for i,x in enumerate(scores):
                before = math.fsum(p for seq,p in masses.items() if seq[:i]==tuple(words[:i]))
                after = math.fsum(p for seq,p in masses.items() if seq[:i+1]==tuple(words[:i+1]))
                self.assertAlmostEqual(math.exp(x),after/before,places=12)

    def test_donor_paths_and_normalized_target_probabilities(self):
        words = ['a','ab','b','a','a','ab']
        self.assertEqual(s.donors(words,False),s.donors(words,True))
        self.assertEqual(s.donors(words,False)[3],['a','b'])
        for audit in (False,True):
            vals = [math.exp(s.mix_target(math.log(p),weight,audit))
                    for p,weight in zip((.2,.3,.5),(s.Fraction(1,3),s.Fraction(2,3),s.Fraction(0)),strict=True)]
            self.assertAlmostEqual(sum(vals),1.)
        a,b = [s.score_words(words,[-2.]*len(words),audit) for audit in (False,True)]
        s.base.near(list(a),list(b))
        self.assertEqual(a[1],dict(words=6,eligible=4,mutable=2,older_only=1,recent_matches=2))

    def test_support_uses_prefix_disagreement_only(self):
        row = dict(line='a a ab b b',group='f1')
        self.assertEqual(s.support_for([row]),dict(mutable=1,groups=1,passes=False))


if __name__=='__main__':
    unittest.main()
