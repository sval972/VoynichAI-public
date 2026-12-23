from fractions import Fraction
from itertools import combinations
import unittest

from tools import E1350 as study


class HistoricalConcentrationTests(unittest.TestCase):
    def test_pair_pool_and_tuple_spelling_inputs(self):
        rows = [dict(group="g",words=["aa","aa","cc","z"]),
                dict(group="g",words=["aa","bb","cc"])]
        a,n = study.select(rows,False,lambda:None)
        converted = [dict(r,words=tuple(tuple(w) for w in r["words"])) for r in rows]
        b,m = study.select(converted,True,lambda:None)
        self.assertEqual((a,n),(b,m))
        pairs = list(combinations(["aa","aa","cc","aa","bb","cc"],2))
        probability = Fraction(sum(x==y for x,y in pairs),len(pairs))
        self.assertEqual(probability,Fraction(4,15))
        self.assertEqual(a[(2,1,3)],[("g",3,1,probability)])
        self.assertEqual(a[(2,0,3)],[("g",3,0,probability)])
        self.assertEqual(n,9)

    def test_exact_cells_and_group_weights(self):
        row = [("g1",25,2,Fraction(1,25)),("g2",5,0,Fraction(1,5))]
        cell = {(n,0,1):row for n in range(1,6)}
        copied = {v:{k:[(f"g{i}",x,y,p) for i,(_,x,y,p) in enumerate(rs*10)]
                     for k,rs in cell.items()} for v in study.VIEWS}
        keys, counts = study.support(copied,dict.fromkeys(study.VIEWS,1500))
        self.assertEqual(len(keys),5)
        self.assertTrue(all(x["passes"] for x in counts.values()))
        self.assertEqual(sum(r["targets"] for r in study.aggregate(cell,sorted(cell)).values()),150)
        self.assertAlmostEqual(sum(r["weight"] for r in study.aggregate(cell,sorted(cell)).values()),5)
        copied[study.VIEWS[0]].pop(keys[0])
        self.assertFalse(any(x["passes"] for x in study.support(copied,dict.fromkeys(study.VIEWS,1500))[1].values()))

    def test_decision_checks_native_first(self):
        positive = dict(mean=.02,low=.01,high=.03)
        zero = dict(mean=0,low=-.003,high=.003)
        d = dict.fromkeys(study.VIEWS,positive)
        self.assertEqual(study.decide(d),"EXCESS_CONCENTRATION_IN_KNOWN_WRITING")
        d.update(dict.fromkeys(study.historical.FORMS,zero))
        self.assertEqual(study.decide(d),"HISTORICAL_CONCENTRATION_WITHIN_ZERO_MARGIN")
        d[study.reuse.VIEWS[0]] = zero
        self.assertEqual(study.decide(d),"NATIVE_CONCENTRATION_GATE_MISSED")
        self.assertEqual(study.decide({}),"UNASSESSABLE_CONCENTRATION_OVERLAP")
