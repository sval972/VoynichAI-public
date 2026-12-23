import unittest
from fractions import Fraction
from itertools import product
from tools.flower_keyword_scoring import checks, comparison, manuscript_decision, sign_tail


def panel(values, native=False):
    labels = ("train", "validation") if native else ("2", "3")
    return [(str(i), labels[i % 2], i % 3, a, b) for i, (a,b) in enumerate(values)]


class PairedFlowers(unittest.TestCase):
    def test_gates_and_reversal(self):
        for outcome, expected in [(("F","V"),True),(("V","F"),False),
                                  (("F","F"),False),(("U","V"),False)]:
            self.assertEqual(checks(panel([outcome]*12),"known")["passed"], expected)
        for a,b in product("FVU",repeat=2):
            self.assertEqual(comparison(b,a), {"W":"L","L":"W","T":"T","U":"U"}[comparison(a,b)])

    def test_sign_distribution(self):
        for n in range(9):
            draws = [sum(bits) for bits in product(range(2), repeat=n)]
            for k in range(n+1):
                self.assertEqual(sign_tail(k,n), Fraction(sum(d>=k for d in draws),len(draws)))

    def test_seven_informative_and_two_books(self):
        self.assertFalse(checks(panel([("F","V")]*6+[("V","V")]*6),"known")["passed"])
        self.assertTrue(checks(panel([("F","V")]*7+[("V","V")]*5),"known")["passed"])
        missing = panel([("F","V"),("F","F")]*7)
        self.assertFalse(checks(missing,"known")["passed"])

    def test_unknown_bounds(self):
        data=[("F","V")]*7+[("U","F")]*3
        lower=checks(panel(data),"known")
        upper=checks(panel(data),"known",True)
        for replacement in product([("F","V"),("V","F"),("V","V")],repeat=3):
            observed=checks(panel(data[:7]+list(replacement)),"known")
            self.assertLessEqual(Fraction(*upper["tail"]),Fraction(*observed["tail"]))
            self.assertLessEqual(Fraction(*observed["tail"]),Fraction(*lower["tail"]))

    def test_native_stability(self):
        positive=panel([("F","V")]*10,True)
        self.assertIn("SUPPORTED",manuscript_decision(positive))
        self.assertTrue(checks(positive,"native")["passed"])
        tied_outside=[(n,s,0 if i<8 else 1,a,b) for i,(n,s,_,a,b) in enumerate(
            panel([("F","V")]*8+[("V","V")]*2,True))]
        self.assertFalse(checks(tied_outside,"native")["passed"])
        self.assertEqual(manuscript_decision(panel([("U","F")]*10,True)),"UNRESOLVED")
        self.assertEqual(manuscript_decision(panel([("V","F")]*10,True)),"FROZEN STRONG ASSOCIATION UNSUPPORTED")
