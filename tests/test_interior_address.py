import unittest

import numpy as np

from tools import E1193 as inside


class InteriorAddressTests(unittest.TestCase):
    def test_hybrid_keeps_boundary_and_removes_interior_interaction(self):
        visits = np.array([[[9, 1], [1, 9], [3, 4]],
                           [[1, 9], [9, 1], [7, 2]],
                           [[6, 3], [2, 4], [0, 0]]])
        frequency = visits + .5
        frequency[-1, -1] = 0
        full = inside.address.normalize(frequency)
        for audit in (False, True):
            hybrid = inside.hybrid_table(visits, full, audit)
            np.testing.assert_equal(hybrid[-1], full[-1])
            np.testing.assert_equal(hybrid[:, -1], full[:, -1])
            np.testing.assert_allclose(hybrid[:-1, :-1], .5)

    def test_roles_for_realistic_word_boundaries(self):
        events = list(inside.base.events([['a'], ['a', 'i', 'o'], ['d', 'a', 'l', 'y']]))
        self.assertEqual([inside.position(cell, age) for cell, age, _ in events], [1, 1, 0, 1, 1, 0, 0])
        with self.assertRaises(AssertionError):
            inside.position(('a', 'o', 'i'), 1)

    def test_joint_and_boundary_decisions(self):
        boundary = dict(full_minus_hybrid=dict(mean=.001, low=-.001, high=.004),
                        hybrid_minus_separable=dict(mean=.02, low=.01, high=.03))
        interior = dict(boundary, full_minus_hybrid=dict(mean=.02, low=.01, high=.03))
        self.assertEqual(inside.decision(dict(ZL=boundary, IT=boundary)), 'BOUNDARY_RULES_SUFFICIENT')
        self.assertEqual(inside.decision(dict(ZL=interior, IT=interior)), 'INTERIOR_JOINT_ADVANTAGE')
        self.assertEqual(inside.decision(dict(ZL=boundary, IT=interior)), 'UNRESOLVED')
