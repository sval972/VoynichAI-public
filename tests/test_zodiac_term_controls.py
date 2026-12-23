from itertools import permutations
import unittest

from tools import zodiac_term_controls as t


class TermControlTests(unittest.TestCase):
    def test_band_permits_rotation_reversal_and_erasures(self):
        self.assertTrue(t.band_keys((0, None, 1, 0), (1, 0, 0, 0)) & 1)
        self.assertFalse(t.band_keys((0, 0, 1, 1), (1, 0, 0, 0)) & 1)

    def test_impossible_multiplicity(self):
        reference = ((0, 6), (1, 6), (2, 6), (3, 6), (4, 6))
        self.assertEqual(t.panel_keys(reference, ((0,) * 10, (0,) * 20)), 0)

    @unittest.skipUnless(
        (t.RAW / "valens_riley_anthologies.pdf").exists(), "Historical sources absent"
    )
    def test_independent_direct_libra_witness(self):
        # Directly compare every allowed anonymous substitution with every possible
        # partition of the circular source. This audit uses no producer layout code.
        # Planet IDs in this test are fixed by the published key order.
        egypt = [4] * 6 + [2] * 8 + [0] * 7 + [1] * 7 + [3] * 2
        valens = [4] * 6 + [2] * 5 + [0] * 8 + [1] * 7 + [3] * 4
        self.assertEqual(t.expand(t.robbins()[0][3]), tuple(egypt))
        self.assertEqual(t.expand(t.riley()[3]), tuple(valens))
        mask = t.masks()[3]
        self.assertEqual(list(map(len, mask)), [20, 10])
        self.assertEqual(sum(sum(b) for b in mask), 27)
        for reverse in (False, True):
            reading = valens.copy()
            if reverse:
                reading.reverse()
                reading = reading[7:] + reading[:7]
            observed = [
                [value if keep else None for value, keep in zip(part, band)]
                for part, band in zip((reading[:20], reading[20:]), mask)
            ]
            choices = []
            for order in ((0, 1), (1, 0)):
                for offset in range(30):
                    ring = egypt[offset:] + egypt[:offset]
                    pos = 0
                    segments = []
                    for k in order:
                        n = len(observed[k])
                        segment = ring[pos : pos + n]
                        options = set()
                        for form in (segment, list(reversed(segment))):
                            for i in range(n):
                                spun = form[i:] + form[:i]
                                constraints = frozenset(
                                    (a, b)
                                    for a, b in zip(observed[k], spun)
                                    if a is not None
                                )
                                if len(dict(constraints)) == len(constraints) and len(
                                    {b for a, b in constraints}
                                ) == len(constraints):
                                    options.add(constraints)
                        segments.append(options)
                        pos += n
                    choices.extend(a | b for a in segments[0] for b in segments[1])
            keys = [
                p
                for p in permutations(range(5))
                if any(all(p[a] == b for a, b in rules) for rules in choices)
            ]
            self.assertEqual(keys, [])
