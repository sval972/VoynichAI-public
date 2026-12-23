import itertools
import unittest

import numpy as np

from tools import E1232 as study


class WordFreeDirectionTests(unittest.TestCase):
    def test_fitted_rows_and_complete_string_mass(self):
        sequences = ((0, 0, 1, 0), (1, 1, 0), (0, 0, 1))
        producer, auditor = (study.fit_sequences(sequences, 2, audit) for audit in (False, True))
        np.testing.assert_array_equal(producer, auditor)
        np.testing.assert_allclose(np.exp2(producer[2, 2]), [2.5/4, 1.5/4])
        np.testing.assert_allclose(np.exp2(producer[0, 2]), [.5, .5])
        for length in range(1, 6):
            for audit in (False, True):
                mass = sum(2**study.score(line, producer, 2, audit)
                           for line in itertools.product(range(2), repeat=length))
                self.assertAlmostEqual(mass, 1., places=14)

    def test_fold_join_and_primary_difference(self):
        frame = [dict(source_index=i, locus=f'L{i}', page=f'f{i+20}', group=f'f{i+20}', fold=i,
                      line=line) for i, line in enumerate(
                          ('a chshq k', 'd cthrolsho f', 'p cfhshol qo', 'y ckhchshs f', 's chodsh y'))]
        rows, groups = [], []
        for i, row in enumerate(frame):
            n = len(study.opened.decode_stream(row['line'].replace(' ', ''), False))
            rows.append(dict(source_index=i, group=row['group'], fold=i, glyphs=n))
            groups.append(dict(group=row['group'], glyphs=n, lines=1, parts={'conditional': [-31., -30.+i/5]},
                               gains={'conditional': 1.+i/5}))
        archive = dict(rows=rows, groups=groups, excluded=[],
                       fits=[dict(groups=sorted(r['group'] for r in rows if r['fold'] != i)) for i in range(5)],
                       totals=dict(lines=5, groups=5, glyphs=sum(row['glyphs'] for row in rows)))
        producer, auditor = (study.evaluate(frame, archive, 0, audit, lambda: None) for audit in (False, True))
        study.base.near(producer, auditor)
        for group in producer['groups']:
            gains = group['gains']
            self.assertAlmostEqual(gains['word_minus_continuous_asymmetry'],
                                   gains['reverse_word_minus_continuous']-gains['forward_word_minus_continuous'])

    def test_decision_distinguishes_asymmetry_and_equivalence(self):
        for mean, low, high, expected in (
            (.006, .002, .01, 'WORD_MODEL_ASYMMETRY'),
            (-.006, -.01, -.002, 'CONTINUOUS_ASYMMETRY'),
            (0., -.003, .003, 'DIRECTIONAL_EQUIVALENCE'),
            (.005, .002, .01, 'UNRESOLVED'),
        ):
            rows = {view: {'word_minus_continuous_asymmetry': dict(mean=mean, low=low, high=high)}
                    for view in ('ZL', 'IT')}
            self.assertEqual(study.decision(rows), expected)
