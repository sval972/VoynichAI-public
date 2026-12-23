from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations
import unittest

from tools import E1347 as study


class InventoryScopeTests(unittest.TestCase):
    def test_group_allocation_against_labeled_permutations(self):
        lines = ["z aa aa bbb", "z ab ac bbb"]
        groups = defaultdict(study.group_data)
        old_groups = defaultdict(lambda: [0]*6)
        for line in lines:
            study.add(groups,"g",line,False)
            study.prior.add(old_groups,"g",line,True)
        old = study.prior.finish(old_groups)
        got = study.finish(groups,old,False)
        self.assertEqual(got,study.finish(groups,old,True))
        raw = [int(a==b)+int(c==d) for a,b,c,d in permutations(["aa","aa","ab","ac"])]
        self.assertEqual(Fraction(got["groups"]["g"]["group_pool"]),Fraction(sum(raw),len(raw)))
        self.assertEqual(Fraction(got["groups"]["g"]["concentration"]),Fraction(2,3))

    def test_single_line_group_has_no_concentration_difference(self):
        groups = defaultdict(study.group_data)
        old_groups = defaultdict(lambda: [0]*6)
        line = "a ab ab b c"
        study.add(groups,"g",line,True)
        study.prior.add(old_groups,"g",line,False)
        got = study.finish(groups,study.prior.finish(old_groups),True)
        self.assertEqual(got["line_concentration"],0)
        self.assertEqual(study.match_probability(Counter(),True),0)

    def test_symmetric_factor_split_with_nonoverlap(self):
        a = dict(pairs=10,group_pool="7/2",length_bins={
            "2":dict(words=8,edges=5,p="1/2"), "3":dict(words=2,edges=1,p="1")})
        b = dict(pairs=10,group_pool="1/2",length_bins={"2":dict(words=4,edges=2,p="1/4")})
        pieces = study.factor_split(a,b)
        self.assertEqual(pieces,(Fraction(7,80),Fraction(9,80),Fraction(1,10)))
        self.assertEqual(study.factor_split(b,a),tuple(-p for p in pieces))

    def test_outcome_requires_both_views_and_original_inventory_gap(self):
        under = dict(flag="UNDER",within=False)
        within = dict(flag="NOT_FLAGGED",within=True)
        x = dict(inventory=under,group_pool=under,line_concentration=within)
        y = dict(inventory=under,group_pool=under,line_concentration=under)
        self.assertEqual(study.decide([x,x]),"GROUP_POOL_LINKED_UNDERPRODUCTION")
        self.assertEqual(study.decide([y,y]),"BOTH_INVENTORY_DEFICITS")
        self.assertEqual(study.decide([x,y]),"MIXED_INVENTORY_DECOMPOSITION")
        y["inventory"] = within
        self.assertEqual(study.decide([x,y]),"LINE_INVENTORY_GATE_MISSED")
