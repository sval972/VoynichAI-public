from fractions import Fraction
from itertools import product
import math
import unittest

from tests import test_E1330 as owned
from tools import E1334 as s


class FixedLengthRepeatTests(unittest.TestCase):
    def setUp(self):
        fixture = owned.MatchedEventMassTests()
        fixture.setUp()
        self.snap,self.fit = fixture.snapshot,fixture.fit
        self.weights = {c:s.role.role_fit(self.snap,p,None) for c,p in self.fit['models'].items()}

    def exact(self, words, classes, prior):
        weights = [float(Fraction(prior)),float(1-Fraction(prior))]
        possible = [list(map(''.join,product('ab',repeat=len(w)))) for w in words]
        masses = []
        for candidate in product(*possible):
            target = ' '.join(candidate)
            mass = math.fsum(w*math.exp(s.role.spelling.score(law,k,target,len(words)+1)
                                        ['conditional_tail_log_probability'])
                             for w,(law,_,k) in zip(weights,classes.values(),strict=True))
            masses.append((candidate,mass))
        result = []
        for j in range(1,len(words)):
            accepted = [(tail,p) for tail,p in masses if tail[:j]==tuple(words[:j])]
            result.append(math.fsum(p for tail,p in accepted if tail[j]==tail[j-1])/
                          math.fsum(p for _,p in accepted))
        return result

    def test_exact_prefix_forecasts_and_class_integration(self):
        a,b = [s.prepare(self.snap,self.fit,self.weights,audit,None) for audit in (False,True)]
        for words in (['a','b','a'],['ab','ba','a'],['a','a']):
            for m in s.MODELS:
                truth = self.exact(words,a[m],'3/7')
                for pack,audit in ((a,False),(b,True)):
                    values = s.probability(words,pack[m],'3/7',audit)
                    for x,y in zip(truth,values,strict=True):
                        self.assertAlmostEqual(x,y,places=12)

    def test_opportunities_include_unequal_lengths(self):
        rows = [dict(group='f1',line='a a a ab'),dict(group='f2',line='b a bb b')]
        support = s.pair_support(rows)
        self.assertEqual(support['pairs'],4)
        self.assertEqual(support['equal_length'],1)
        self.assertEqual(support['observed'],1)
        self.assertFalse(support['passes'])


if __name__=='__main__':
    unittest.main()
