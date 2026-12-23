import itertools
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from fullform_correspondence import assign, evaluate, learn
from bath_historical_control import choose


class HistoricalPilot(unittest.TestCase):
    def test_assignment_oracle(self):
        rng=random.Random(728)
        for n in range(1,6):
            for _ in range(15):
                costs=[[rng.randrange(-3,4) for _ in range(n)] for _ in range(n)]
                optimum=min(sum(row[j] for row,j in zip(costs,p)) for p in itertools.permutations(range(n)))
                self.assertEqual(optimum,assign(costs)[0])

    def test_alignment_unique_and_tied(self):
        left=["abc","b","ba","babc"]
        right=["2123","21","2","123"]
        mapped=learn(left,right)
        self.assertEqual(dict(zip("abc","123")),mapped)
        self.assertEqual(0,evaluate({"a":"ab","b":"bc"},{"c":"23","d":"12"},mapped)["loss"])
        ties=evaluate({"a":"ab","b":"ab"},{"c":"12","d":"12"},mapped)
        self.assertEqual([None,None],list(ties["choices"].values()))

    def test_bath_margin(self):
        self.assertIsNone(choose({"a":.23,"b":.22}))
        self.assertIsNone(choose({"a":.19,"b":.10}))
        self.assertEqual("a",choose({"a":.25,"b":.21}))
