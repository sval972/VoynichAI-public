import unittest

import numpy as np

from tools import E1233 as study


class ContinuousEdgeTests(unittest.TestCase):
    def test_balanced_edge_counts_have_no_internal_term(self):
        training = [[0, 1, 2, 0, 1], [2, 0, 2, 0], [1, 1, 0, 1, 1]]
        for audit in (False, True):
            a, c = study.pair_normalizers(training, 3, audit)
            np.testing.assert_array_equal(a, c)
            forward = study.continuous.fit_sequences(training, 3, audit)
            reverse = study.continuous.fit_sequences([line[::-1] for line in training], 3, audit)
            self.assertEqual(study.components([0, 0, 1, 2, 0], forward, reverse, a, c, 3, audit)[1], 0.)

    def test_components_sum_to_reversed_score_with_unbalanced_ends(self):
        training = [[0, 1, 0, 0, 2], [0, 0, 1, 2], [0, 1, 1, 0, 2]]
        results = []
        for audit in (False, True):
            a, c = study.pair_normalizers(training, 3, audit)
            forward = study.continuous.fit_sequences(training, 3, audit)
            reverse = study.continuous.fit_sequences([line[::-1] for line in training], 3, audit)
            result = []
            for line in ([0, 1, 2], [2, 0, 1, 0, 2, 1], [0, 0, 1, 2, 2]):
                endpoint, internal = study.components(line, forward, reverse, a, c, 3, audit)
                forward_score = study.continuous.score(line, forward, 3, audit)
                reverse_score = study.continuous.score(line[::-1], reverse, 3, audit)
                self.assertAlmostEqual(endpoint + internal, reverse_score - forward_score)
                result.append([endpoint, internal])
            self.assertNotEqual(result[1][1], 0.)
            results.append(result)
        np.testing.assert_allclose(*results, atol=1e-14, rtol=0)

    def test_fold_scoring_reconstructs_sealed_continuous_scores(self):
        frame = [dict(source_index=i, locus=f'L{i}', page=f'f{i+20}', group=f'f{i+20}', fold=i, line=line)
                 for i, line in enumerate(('a chshq k', 'd cthrolsho f', 'p cfhshol qo', 'y ckhchshs f', 's chodsh y'))]
        rows = [dict(source_index=i, group=row['group'], fold=i,
                     glyphs=len(study.opened.decode_stream(row['line'].replace(' ', ''), False)))
                for i, row in enumerate(frame)]
        archive = dict(rows=rows, excluded=[], totals=dict(lines=5, groups=5, glyphs=sum(r['glyphs'] for r in rows)),
                       groups=[dict(group=r['group'], glyphs=r['glyphs'], lines=1,
                                    parts={'conditional': [-31., -30.]}, gains={'conditional': 1.}) for r in rows],
                       fits=[dict(groups=sorted(r['group'] for r in rows if r['fold'] != i)) for i in range(5)])
        old = study.continuous.evaluate(frame, archive, 0, False, lambda: None)
        producer, auditor = (study.evaluate(frame, old, 0, audit, lambda: None) for audit in (False, True))
        study.base.near(producer, auditor)
        for row in producer['rows']:
            self.assertAlmostEqual(row['endpoint']+row['internal'], row['total'])
