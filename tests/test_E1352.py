from fractions import Fraction
import unittest

from tools import E1352 as study


def frame(split,join):
    a,b = study.POLICIES
    rows = {a:[],b:[]}
    for i,(x,y) in enumerate(zip(split,join,strict=True)):
        row = dict(locus=f"f1r.{i}",page="f1r",group="f1",fold=0)
        rows[a].append(dict(row,source_index=i,line=x))
        rows[b].append(dict(row,source_index=100+i,line=y))
    return dict(rows=rows)


class StableSpanTests(unittest.TestCase):
    def test_interval_intersection_and_roles_survive_prefix_change(self):
        x = frame(["a b aa bb","aa cc x y aa"],["ab aa bb","aa cc xy aa"])
        a = study.align(x,False,lambda:None)
        b = study.align(x,True,lambda:None)
        self.assertEqual(a,b)
        records,pool = a
        self.assertEqual(records[0][0]["stable_spans"],[[2,4],[4,6]])
        self.assertEqual(records[0][1],[("aa","interior"),("bb","last")])
        self.assertEqual(pool["f1",2,"last"]["aa"],1)
        self.assertNotIn("a",pool.get(("f1",1,"first"),{}))

    def test_counts_do_not_turn_distant_words_into_adjacent_endpoint(self):
        rows = frame(["aa x y aa aa","ab aa x y aa"],["aa xy aa aa","ab aa xy aa"])
        records,pools = study.align(rows,False,lambda:None)
        numeric,ledger = study.measure(records,pools,False,lambda:None)
        self.assertEqual((numeric,ledger),study.measure(records,pools,True,lambda:None))
        self.assertEqual(numeric["f1"]["pairs"],6)
        self.assertEqual(numeric["f1"]["matches"],4)
        self.assertEqual(Fraction(numeric["f1"]["expected"]),4)
        self.assertEqual(ledger[0]["affected_pairs"],[[1,0],[3,0]])

    def test_role_agreement_and_invalid_pair_rejected(self):
        self.assertEqual(study.spans(("a","bb","cc"),True),study.spans(["a","bb","cc"],False))
        with self.assertRaises(AssertionError):
            study.align(frame(["a b c"],["ab d"]),True,lambda:None)

    def test_margin_and_support_outcomes(self):
        self.assertEqual(study.decide({}),"UNASSESSABLE_STABLE_SPANS")
        self.assertEqual(study.decide(dict(mean=6,low=1,high=10)),"STABLE_SPAN_CONCENTRATION_POSITIVE")
        self.assertEqual(study.decide(dict(mean=-6,low=-10,high=-1)),"STABLE_SPAN_CONCENTRATION_NEGATIVE")
        self.assertEqual(study.decide(dict(mean=0,low=-2,high=3)),"STABLE_SPAN_CONCENTRATION_WITHIN_ZERO_MARGIN")
        self.assertEqual(study.decide(dict(mean=6,low=-1,high=12)),"UNRESOLVED")
