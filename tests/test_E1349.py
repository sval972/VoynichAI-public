from fractions import Fraction
from itertools import permutations
import unittest

from tools import E1349 as study


def frame(n=25):
    return [dict(source_index=100*g+i,group=f"g{g}",fold=g%5,
                 line=("z aa aa aa aa aa" if (g+i)%3 else "z aa ab ac ab aa"))
            for g in range(n) for i in range(12)]


class ConcentrationPersistenceTests(unittest.TestCase):
    def test_role_fixed_reference_matches_labeled_permutations(self):
        lines = [(0,("aa","aa","ab")), (1,("ab","aa","aa"))]
        h = study.half(lines,False)
        self.assertEqual(h,study.half(lines,True))
        actual = []
        for a,b,c,d in permutations(["aa","aa","ab","aa"]):
            for e,f in permutations(["ab","aa"]):
                actual.append(sum((a==b,a==e,b==e,c==d,c==f,d==f)))
        self.assertEqual(h["pairs"],6)
        self.assertEqual(h["matches"],2)
        self.assertEqual(Fraction(h["expected"]),Fraction(sum(actual),len(actual)))

    def test_hash_splits_use_disjoint_balanced_lines(self):
        rows = [(i,("aa","aa")) for i in range(13)]
        p = study.partition("g",rows,3,False)
        self.assertEqual(p,study.partition("g",list(reversed(rows)),3,True))
        self.assertEqual([len(x["lines"]) for x in p],[7,6])
        self.assertFalse(set(p[0]["lines"])&set(p[1]["lines"]))

    def test_owned_end_to_end_and_fold_exclusion(self):
        rows = frame()
        a,b = [study.run(audit,lambda _:rows,lambda:None) for audit in (False,True)]
        study.base.near(a,b)
        for r in a["results"].values():
            self.assertEqual(r["support"]["scoreable_groups"],25)
            self.assertAlmostEqual(r["mse"]["nonpersistent_mse"]-r["mse"]["persistent_mse"],
                                   r["contrasts"]["gain"]["summary"]["mean"])
        groups = study.prepare(rows,False,lambda:None)
        self.assertEqual(study.fit(groups,0,0),study.fit({g:r for g,r in groups.items() if r["fold"]},0,0))
        inadequate = study.run(False,lambda _:frame(10),lambda:None)
        self.assertEqual(inadequate["outcome"],"UNASSESSABLE_PERSISTENCE_SUPPORT")
        self.assertTrue(all("scored" not in r for r in inadequate["results"].values()))

    def test_joint_score_and_margin(self):
        win = dict(mean=30,low=2,high=50)
        lose = dict(mean=-30,low=-50,high=-2)
        for r, verdict in [(win,"PERSISTENT_CONCENTRATION_PREFERRED"),
                           (lose,"NONPERSISTENT_CONCENTRATION_PREFERRED")]:
            d = dict.fromkeys(study.base.VIEWS,dict(gain=r))
            self.assertEqual(study.decision(d),verdict)
            d[study.base.VIEWS[0]] = dict(gain=dict(mean=1,low=-1,high=3))
            self.assertEqual(study.decision(d),"UNRESOLVED")
