import unittest

import numpy as np

from tools import E1313 as study


class ReplacementTests(unittest.TestCase):
    def test_all_positions_match_full_word_factors(self):
        donor = (0, 1, 2, 1)
        weights = [np.arange(1+i, 49+i).reshape(4, 4, 3) for i in range(4)]
        for j in range(len(donor)):
            producer = study.baseline(donor, j, 2, weights, False)
            auditor = study.baseline(donor, j, 2, weights, True)
            np.testing.assert_allclose(producer, auditor)
            self.assertAlmostEqual(sum(producer), 1.)
            self.assertEqual(producer[donor[j]], 0.)

    def test_exclusions_remove_held_fold_and_both_skeleton_directions(self):
        same = (1, 1)
        other = (0, 1)
        records = [dict(fold=1, skeleton=same, source_sign=0, target_sign=1),
                   dict(fold=1, skeleton=same, source_sign=1, target_sign=0),
                   dict(fold=1, skeleton=other, source_sign=0, target_sign=2),
                   dict(fold=0, skeleton=other, source_sign=1, target_sign=2)]
        def probability(row):
            p = np.full(3, .5)
            p[row['source_sign']] = 0.
            return p

        total, withheld = study.calibration(study.training_for(records, 0), {same}, probability, 3, lambda: None)
        observed, expected = total-withheld[same]
        self.assertEqual(observed.sum(), 1.)
        self.assertEqual(observed[0, 2], 1.)
        np.testing.assert_array_equal(expected[0], [0, .5, .5])
        np.testing.assert_array_equal(expected[1], [0, 0, 0])

    def test_probability_corrections_normalize_and_direction_is_distinct(self):
        p = np.array([0., .3, .7])
        observed = [[0, 10, 0], [1, 0, 0], [9, 0, 0]]
        expected = [[0, 3, 7], [.5, 0, .5], [4.5, 4.5, 0]]
        values = [study.gains(p, 0, i, np.array([observed, expected])) for i in (1, 2)]
        for law in ('direction', 'symmetric', 'base'):
            self.assertAlmostEqual(sum(p[i]*2**v[law] for i, v in zip((1, 2), values)), 1.)
        self.assertGreater(values[0]['direction'], values[0]['symmetric'])

    def test_exact_pair_selection_and_repeated_donor_collapse(self):
        frame = [dict(source_index=i, locus=f'f0r.{i}', page='f0r', group='f0', fold=0, line=text)
                 for i, text in enumerate(('HIDDEN aaa aaa oaa', 'MASK ooo ooo', 'MASK ooo aaa'), 1)]
        layout = dict(NO_PREVIOUS_LABEL=1, WITH_PREVIOUS_LABEL=2, NO_DONOR_LENGTH=1, TARGET=1)
        expected = dict(lines=3, visible_targets=1, layout=layout)
        for audit in (False, True):
            rows, excluded = study.train.train_tails(frame, audit)
            result, pairs = study.prepare(rows, excluded, expected, lambda: None)
            row, = pairs
            self.assertEqual(row['position'], 0)
            self.assertEqual(row['skeleton'], (study.mass.address.INDEX['a'],)*2)
            self.assertEqual(row['calibration_count'], 0)
            self.assertFalse(result['support']['passes'])


if __name__ == '__main__':
    unittest.main()
