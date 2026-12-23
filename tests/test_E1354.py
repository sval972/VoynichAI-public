from fractions import Fraction
from itertools import combinations
import unittest

from tools import E1354 as study


class ConditionalConcentrationTests(unittest.TestCase):
    def test_pool_expectation_with_fixed_all_pair_denominator(self):
        lines = [dict(group="g",words=["aa","aa","b"]),
                 dict(group="g",words=["aa","cc","d"])]
        p = study.cohort(lines,False,lambda:None)
        self.assertEqual(p,study.cohort(lines,True,lambda:None))
        g = p["groups"]["g"]
        pool = ["aa","aa","aa","cc"]
        pairs = list(combinations(pool,2))
        probability = Fraction(sum(a==b for a,b in pairs),len(pairs))
        self.assertEqual(Fraction(g["expected"]),2*probability)
        self.assertEqual((g["pairs"],g["same_length"],g["observed"]),(6,2,1))
        self.assertEqual(p["residual"],0)

    def test_support_compares_identical_group_denominators(self):
        groups = {str(i):dict(lines=1,pairs=150,residual="0") for i in range(12)}
        alternate = {k:dict(v,residual="1/100") for k,v in groups.items()}
        observed = dict(groups=groups)
        self.assertTrue(study.check_support(observed,[observed]*38+[dict(groups=alternate)])["passes"])
        self.assertFalse(study.check_support(observed,[observed]*39)["passes"])
        alternate["0"]["pairs"] = 151
        with self.assertRaises(AssertionError):
            study.check_support(observed,[observed]*38+[dict(groups=alternate)])

    def test_discriminating_direction_requires_both_readings_and_fixed_margin(self):
        s = dict.fromkeys(study.VIEWS,dict(passes=True))
        obs = dict(observed=8,expected=4,residual=4)
        same = dict(observed=7.5,expected=4,residual=3.5)
        high = dict(observed=8.5,expected=4,residual=4.5)
        low = dict(observed=5,expected=4,residual=1)
        in_range = study.compare(obs,[same]*20+[high]*19)
        short = study.compare(obs,[low]*39)
        self.assertEqual(study.decide(s,dict.fromkeys(study.VIEWS,in_range)),"CONCENTRATION_WITHIN_CONDITIONAL_REFERENCE")
        self.assertEqual(study.decide(s,dict.fromkeys(study.VIEWS,short)),"CONDITIONAL_CONCENTRATION_UNDERPRODUCED")
        self.assertEqual(study.decide(s,dict(zip(study.VIEWS,(short,in_range),strict=True))),"UNRESOLVED")

    def test_frozen_inventory_of_archived_sources(self):
        packet = study.base.load(study.old.LIST)
        study.old.sources_valid(packet["sources"])
        self.assertEqual(len(packet["sources"]),392)
        with self.assertRaises(AssertionError):
            study.old.sources_valid({})
