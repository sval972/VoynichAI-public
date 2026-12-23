from itertools import product
import unittest

import numpy as np

from src.statistics.continuous_line import ContinuousLine
from tools import E1358 as study


class ConditionalWordBudgetTests(unittest.TestCase):
    def test_joint_paths_against_exhaustive_valid_lines(self):
        a,b="a","b"
        law=ContinuousLine(["ab a b","bb a a","a ab aa"],(a,b))
        snapshot=law.snapshot()["lm"]
        engine=study.CountMarginals(snapshot)
        args=(engine.first,engine.glyph,engine.space,engine.end,engine.jump)
        paths=np.zeros((5,4))
        for n in range(1,5):
            for glyphs in product((a,b),repeat=n):
                for breaks in product((0,1),repeat=n-1):
                    seq=glyphs[0]+"".join((" " if cut else "")+u for u,cut in zip(glyphs[1:],breaks))
                    paths[n,sum(breaks)]+=np.exp(law.log_probability(seq))
        for audit in (False,True):
            np.testing.assert_allclose(study.joint(*args,4,audit,lambda:None),paths,rtol=1e-10,atol=1e-13)

    def test_single_eligible_count_and_reweighting(self):
        self.assertEqual(study.normalize([.1],[None,0.,0.,-2.],dict(p="1/2"),False),
                         dict(CONTINUOUS=[1.],WORD=[1.]))
        word=[None,0.,0.,-2.,-2.]
        fit=dict(p="1/3")
        p=study.normalize([.2,.8],word,fit,False)
        study.base.near(p,study.normalize([.2,.8],word,fit,True))
        self.assertNotEqual(p["WORD"],p["CONTINUOUS"])

    def test_complete_projection_including_unobserved_counts(self):
        law=ContinuousLine(["ab a b","bb a a","a ab aa"],("a","b"))
        model=law.snapshot()["lm"]
        output=study.project(model,dict(p="1/2"),12,False,lambda:None)
        audit=study.project(model,dict(p="1/2"),12,True,lambda:None)
        study.base.near({str(k):v for k,v in output.items()},{str(k):v for k,v in audit.items()})
        self.assertEqual(len(output[12]["WORD"]),10)
        self.assertTrue(all(p>0 for p in output[12]["WORD"]))

    def test_original_exact_input_count(self):
        self.assertEqual(len(study.sources()),22)
        self.assertTrue(all(p in study.sources() for p in study.FRAMES.values()))
