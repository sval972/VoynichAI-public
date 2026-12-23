import unittest
from src.statistics.campaign_scoring import Comparison, FULL, REDUCED, calibration_counts, decision, joint_distance


class ScoringTests(unittest.TestCase):
    def test_denominator_after_omission(self):
        d = dict.fromkeys(range(13,28), 0)
        s = dict.fromkeys(d, 1)
        d[26] = 2
        self.assertAlmostEqual(joint_distance(d,s,FULL),1/12)
        self.assertAlmostEqual(joint_distance(d,s,REDUCED),1/3)
        del s[20]
        self.assertIsNone(joint_distance(d,s,FULL))
        self.assertIsNotNone(joint_distance(d,s,REDUCED))

    def test_missing_family_tie_counts_once_and_present_tie_fails(self):
        names = ["a","b","c"]
        trials = [(f"{t}{i}", t, [t] if i<8 else names,
                   [x for x in names if x!=t] if i==0 else []) for t in names for i in range(10)]
        counts = calibration_counts(trials,names)
        self.assertTrue(all(r["pass"] and r["false_admissions"]==1 for r in counts.values()))
        with self.assertRaises(ValueError):
            calibration_counts(trials[:-1], names)

    def test_other_reading_still_controls_choice(self):
        names = frozenset(("a","b"))
        lead = Comparison(True,True,names,frozenset({("a","b")}))
        missing = Comparison(False,True,names,frozenset())
        tie = Comparison(True,True,names,frozenset())
        contrary = Comparison(True,True,frozenset({"b"}),frozenset())
        full = dict(ZL=lead, IT=lead)
        for other, choice, label in [(contrary,None,"contrary"),(tie,"a","tie"),(lead,"a","retained")]:
            r = decision(names,full,dict(ZL=missing,IT=other))
            self.assertEqual((r["full_leader"],r["choice"],r["sensitivity"]),("a",choice,dict(ZL="unassessable",IT=label)))
        self.assertIsNone(decision(names,dict(ZL=lead,IT=tie),full)["full_leader"])
