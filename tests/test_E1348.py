from collections import Counter
from fractions import Fraction
from itertools import combinations
import unittest

from tools import E1348 as study


def line(i, text):
    return dict(source_index=i, group=str(i%25), fold=i%5, line=text)


class RepeatMomentsTests(unittest.TestCase):
    def test_group_counts_against_enumerated_pairs_and_triples(self):
        rows = [line(0, "z aa aa ab aa"), line(25, "z aa ab ab bb")]
        groups = study.prepare(rows,False)
        self.assertEqual(groups,study.prepare(rows,True))
        first, second = [r["line"].split()[1:] for r in rows]
        within = list(combinations(first,2))+list(combinations(second,2))
        between = [(a,b) for a in first for b in second]
        triples = list(combinations(first,3))+list(combinations(second,3))
        counts = [len(within),sum(a==b for a,b in within),
                  len(between),sum(a==b for a,b in between),
                  len(triples),sum(a==b==c for a,b,c in triples)]
        self.assertEqual(groups["0"]["counts"][2],counts)

    def test_smoothed_base_against_explicit_alphabet_distribution(self):
        alphabet = study.base.ALPHABET
        w = Counter({alphabet[0]:3,alphabet[1]:1})
        mass = [Fraction(99,100)*Fraction(w[g],4)+Fraction(1,100*len(alphabet))
                for g in alphabet]
        self.assertEqual(study.moments(w,1),tuple(sum(p**k for p in mass) for k in (2,3)))

    def test_anchor_probability_formula_equals_label_enumeration(self):
        p2,p3 = .31,.13
        for g,l in ((0.,0.),(.2,.11),(.25,.375)):
            probabilities = []
            for k in (1,4):
                p = study.triple(p2,p3,g,l,k,False)
                self.assertAlmostEqual(p,study.triple(p2,p3,g,l,k,True))
                probabilities.append(p)
            self.assertAlmostEqual(probabilities[0]-probabilities[1],l**3/2*(1-3*p2+2*p3))

    def test_owned_end_to_end_and_fit_isolation(self):
        templates = ("z aa ab aa ab","z ab ab ab ac","z aa ac aa ac","z aa aa aa ab")
        frame = [line(i,templates[i%4]) for i in range(1200)]
        a,b = [study.run(audit,lambda _: frame,lambda:None) for audit in (False,True)]
        study.base.near(a,b)
        for r in a["results"].values():
            self.assertTrue(r["support"]["passes"])
        all_groups = study.prepare(frame,False)
        self.assertEqual(study.fit(all_groups,0),study.fit({g:x for g,x in all_groups.items() if x["fold"]},0))

    def test_triplet_comparison_requires_pair_calibration(self):
        near = dict(mean=0,low=-.001,high=.001)
        win = dict(mean=.002,low=.001,high=.003)
        v = dict(within_residual=near,between_residual=near,one_residual=near,four_residual=near,one_four=win)
        self.assertEqual(study.decide(dict.fromkeys(study.base.VIEWS,v)),"ONE_LINE_ANCHOR_PREFERRED")
        v["within_residual"] = dict(mean=.006,low=.004,high=.008)
        self.assertEqual(study.decide(dict.fromkeys(study.base.VIEWS,v)),"PAIR_CALIBRATION_MISSED")
