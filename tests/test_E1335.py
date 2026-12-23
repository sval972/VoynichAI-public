from fractions import Fraction
from itertools import permutations
import unittest

from tools import E1335 as s


class LengthFixedInventoryTests(unittest.TestCase):
    def test_exhaustive_assignments_match_both_paths(self):
        words = ['abc','abc','aac','ab','ab','ad','aba']
        for edges in (False,True):
            def key(w):
                return (len(w),w[0],w[-1]) if edges else len(w)
            labels = list(map(key,words))
            allowed = [p for p in set(permutations(words)) if list(map(key,p))==labels]
            counts = [sum(x==y for x,y in zip(p,p[1:])) for p in allowed]
            mutable = sum(len({p[i]==p[i+1] for p in allowed})==2 for i in range(len(words)-1))
            expected = Fraction(sum(counts),len(counts)),mutable
            for audit in (False,True):
                self.assertEqual(s.reference(words,edges,audit),expected)

    def test_deterministic_zeros_and_ones_retained(self):
        self.assertEqual(s.reference(['a','a','bb'],False,False),(Fraction(1),0))
        self.assertEqual(s.reference(['ab','ac'],True,True),(Fraction(0),0))

    def test_guard_and_equivalence_are_separate(self):
        positive = dict(mean=.05,low=.025,high=.08)
        equal = dict(mean=.0,low=-.007,high=.009)
        support = dict.fromkeys(s.VIEWS,dict(length=dict(passes=True)))
        data = dict.fromkeys(s.VIEWS,dict(length=equal,inventory_minus_choice=positive))
        self.assertEqual(s.decide(data,support),'INVENTORY_SUFFICIENT_AT_MARGIN')
        self.assertEqual(s.decide(data,dict.fromkeys(s.VIEWS,dict(length=dict(passes=False)))),
                         'UNASSESSABLE_ORDER_SUPPORT')
        data = dict.fromkeys(s.VIEWS,dict(length=positive,inventory_minus_choice=positive))
        self.assertEqual(s.decide(data,support),'ADJACENCY_EXCESS_AT_FIXED_INVENTORY')


if __name__=='__main__':
    unittest.main()
