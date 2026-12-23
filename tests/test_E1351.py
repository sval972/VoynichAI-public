from fractions import Fraction
from itertools import permutations
import unittest

from tools import E1351 as study


class PairedSpacingConcentrationTests(unittest.TestCase):
    def test_group_pool_keeps_first_internal_and_last_words_separate(self):
        rows = [dict(group="g",line="aa aa ac aa"),
                dict(group="g",line="ac aa ac ac")]
        observed,n = study.select(rows,False,lambda:None)
        direct,m = study.select(rows,True,lambda:None)
        self.assertEqual((observed,n),(direct,m))
        self.assertEqual(n,12)
        expected = 0
        checked = 0
        for starts in permutations(["aa","ac"]):
            for mids in permutations(["aa","ac","aa","ac"]):
                for ends in permutations(["aa","ac"]):
                    for words in [(starts[0],*mids[:2],ends[0]),(starts[1],*mids[2:],ends[1])]:
                        expected += sum(a==b for i,a in enumerate(words) for b in words[i+1:])
                    checked += 1
        total = sum(trials*p for rs in observed.values() for _,trials,_,p in rs)
        self.assertEqual(total,Fraction(expected,checked))

    def test_matched_cells_give_equal_total_weight(self):
        cell = {(n,"first","last",0,0): [(str(i),2,int(i%2==0),Fraction(1,20)) for i in range(20)]
                for n in range(1,6)}
        cells = dict.fromkeys(study.POLICIES,cell)
        keys,support = study.known.support(cells,dict.fromkeys(study.POLICIES,200))
        self.assertTrue(all(r["passes"] for r in support.values()))
        scores = study.known.aggregate(cell,keys)
        got = study.known.previous.paired(dict.fromkeys(study.POLICIES,scores),1351000,True)
        a,b = study.POLICIES
        self.assertEqual(got["draws"][a],got["draws"][b])
        self.assertAlmostEqual(got["summaries"][a]["mean"],.20)

    def test_joint_verdict_and_signed_difference(self):
        positive = dict(mean=.02,low=.01,high=.03)
        d = dict.fromkeys(study.POLICIES,positive)
        for delta, verdict in [
            (dict(mean=0,low=-.002,high=.003),"CONCENTRATION_PERSISTS_WITHIN_POLICY_MARGIN"),
            (dict(mean=.015,low=.002,high=.03),"BOTH_POSITIVE_DIFFERENT_MAGNITUDES"),
            (dict(mean=.002,low=-.009,high=.014),"BOTH_POSITIVE_DIFFERENCE_UNRESOLVED"),
        ]:
            self.assertEqual(study.decide(d,delta),verdict)
        self.assertEqual(study.decide({},None),"UNASSESSABLE_POLICY_OVERLAP")

    def test_projection_preserves_unchanged_glyphs_when_first_word_changes(self):
        a,b = study.POLICIES
        line = dict(locus="f1r.1",page="f1r",group="f1",fold=0,policies={
            a:dict(source_index=1,tokens=["a","b","c","d"]),
            b:dict(source_index=2,tokens=["ab","c","d"])})
        scope = dict(group_folds={"f1":0},fit_groups={"0":[]})
        split = {"f1":dict(split="train",pages=["f1r"])}
        packet = dict(selected=[line],excluded=[])
        producer = study.prior.layout.project(packet,scope,split,False)
        self.assertEqual(producer,study.prior.layout.project(packet,scope,split,True))
        self.assertEqual(producer["rows"][b][0]["line"],"ab c d")
