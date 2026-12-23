from fractions import Fraction
from itertools import product
import math
import unittest

from tools import E1190 as profiles


class ProfileSwitchingTests(unittest.TestCase):
    def test_matches_exact_enumeration_with_shared_anchor(self):
        prior = Fraction(2, 5)
        pi = (prior, 1 - prior)
        chains = [[(Fraction(1, 3), Fraction(3, 4)), (Fraction(2, 3), Fraction(1, 4))],
                  [(Fraction(3, 5), Fraction(1, 5)), (Fraction(1, 4), Fraction(2, 3)),
                   (Fraction(2, 7), Fraction(3, 7))]]
        answer = Fraction(0)
        for anchor in range(2):
            path_masses = []
            for chain in chains:
                mass = Fraction(0)
                for tail in product(range(2), repeat=len(chain) - 1):
                    path = (anchor, *tail)
                    probability = math.prod(row[c] for c, row in zip(path, chain))
                    for i, j in zip(path, path[1:]):
                        probability *= Fraction(7, 8) * (i == j) + pi[j] / 8
                    mass += probability
                path_masses.append(mass)
            answer += pi[anchor] * math.prod(path_masses)
        logs = [[tuple(map(math.log, row)) for row in chain] for chain in chains]
        for audit in (False, True):
            self.assertAlmostEqual(math.exp(profiles.laws(logs, prior, audit)['switch']), answer)

    def test_same_marginal_and_no_link_equality(self):
        for target in range(4):
            chain = [(0., 0.)] * 4
            chain[target] = (math.log(.2), math.log(.6))
            scores = profiles.laws([chain], Fraction(1, 3), False)
            for label in ('leaf', 'iid', 'switch'):
                self.assertAlmostEqual(math.exp(scores[label]), (.2 + 2 * .6) / 3)
        result = profiles.laws([[(-1., -2.)], [(-4., -.5)]], Fraction(1, 3), True)
        self.assertEqual(result['leaf'], result['switch'])

    def test_switch_depends_on_order_and_avoids_underflow(self):
        a, b = (-10000., -10100.), (-10100., -10000.)
        x = profiles.laws([[a, a, b, b]], Fraction(1, 2), False)
        y = profiles.laws([[a, b, a, b]], Fraction(1, 2), True)
        self.assertEqual(x['leaf'], y['leaf'])
        self.assertEqual(x['iid'], y['iid'])
        self.assertGreater(x['switch'], y['switch'])
        self.assertTrue(math.isfinite(y['switch']))
        profiles.base.near(x, profiles.laws([[a, a, b, b]], Fraction(1, 2), True))

    def test_chain_geometry_includes_isolated_lines(self):
        rows = [dict(locus='f1r.4', page='f1r', predecessor_locus=None),
                dict(locus='f1r.2', page='f1r', predecessor_locus='f1r.1'),
                dict(locus='f1r.1', page='f1r', predecessor_locus=None)]
        for audit in (False, True):
            self.assertEqual(profiles.chain_loci(rows, audit), [['f1r.1', 'f1r.2'], ['f1r.4']])
        rows[0]['predecessor_locus'] = 'f1r.2'
        with self.assertRaises(AssertionError):
            profiles.chain_loci(rows, False)
