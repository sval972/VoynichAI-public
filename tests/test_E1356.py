from random import Random
import unittest

from tools import E1356 as s


class BoundaryPropensityTests(unittest.TestCase):
    def setUp(self):
        self.rows=[dict(line="abc ab ab"),dict(line="a b c"),dict(line="abc abc abc c")]
        self.c=s.counts(self.rows)

    def test_odds_tilt_preserves_eos_and_glyph_odds(self):
        base=s.fit(self.c,1)
        for factor in (.5,2):
            tilt=s.fit(self.c,factor)
            for x in s.LETTERS:
                a,b=base[x],tilt[x]
                self.assertAlmostEqual(a[s.END],b[s.END])
                self.assertAlmostEqual(a["a"]/a["b"],b["a"]/b["b"])
                self.assertAlmostEqual(b[s.SPACE]/b["a"],factor*a[s.SPACE]/a["a"])
            self.assertEqual(base[s.START],tilt[s.START])
            self.assertEqual(base[s.SPACE],tilt[s.SPACE])

    def test_selection_mass_and_replay(self):
        rows=s.fit(self.c,2)
        a,b=[s.Engine(rows,audit) for audit in (False,True)]
        self.assertAlmostEqual(a.normalizer,b.normalizer,places=11)
        r,q=Random(6),Random(6)
        for _ in range(100):
            x,y=a.generate(r,False),b.generate(q,True)
            self.assertEqual(x,y)
            self.assertGreaterEqual(x[0].count(" "),2)
            self.assertNotIn("  ",x[0])
            self.assertAlmostEqual(a.score(x[0],False),b.score(x[0],True))

    def test_identical_single_line_marginals(self):
        engines=[{k:s.Engine(s.fit(self.c,z),False) for k,z in (("BASE",1),("LOW",.5),("HIGH",2))}]
        got=s.group_scores([dict(line="ab ab abc",group="g",fold=0)],engines,False)
        self.assertAlmostEqual(got["g"]["group_iid"],0)

    def test_statistics_keep_repeats_and_generated_count_separate(self):
        r=s.statistics([("g","b aa aa cc"),("g","b aa cc")],False,lambda:None)
        self.assertEqual(r["mean_words"],3.5)
        self.assertEqual(r,s.statistics([("g","b aa aa cc"),("g","b aa cc")],True,lambda:None))
