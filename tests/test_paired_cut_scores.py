import unittest

import numpy as np

from tools import E1237 as study


def row(i, line, group=None):
    g = group or f'f{20+i}'
    return dict(source_index=i, locus=f'L{i}', page=g, group=g, fold=i % 5, line=line)


class PairedCutTests(unittest.TestCase):
    def test_join_retains_distinct_masks_and_reports_all_rejections(self):
        zl = [row(0, 'a chsh q'), row(1, 'a chsh q'), row(2, 'a chsh q'), row(3, 'a chsh q')]
        it = [row(0, 'ach sh q'), row(1, 'a chsh q'), row(2, 'o chsh q'), row(4, 'a chsh q')]
        for audit in (False, True):
            pairs, evidence = study.matched_lines((zl, it), audit)
            self.assertEqual([d['status'] for d in evidence['dispositions']],
                             ['DISPUTED_MASK', 'SAME_MASK', 'DIFFERENT_GLYPH_STREAM',
                              'MISSING_ADMITTED_WITNESS', 'MISSING_ADMITTED_WITNESS'])
            self.assertEqual(len(pairs), 2)
            self.assertFalse(evidence['support']['passes'])

    def test_known_count_cross_scores_and_fold_agreement(self):
        zl = [row(i, 'a chsh oq r') for i in range(5)]
        it = [row(i, 'ach shoq r') for i in range(5)]
        records = []
        for audit in (False, True):
            pairs, _ = study.matched_lines((zl, it), audit)
            result = study.evaluate(pairs, audit, lambda: None)
            for evidence in result['rows']:
                self.assertEqual(evidence['counts'], [4, 3])
                self.assertTrue(np.all(np.asarray(evidence['scores']) <= 0))
                z, i = evidence['scores']
                self.assertAlmostEqual(evidence['gains']['interaction'], (z[0]-z[1])-(i[0]-i[1]))
            records.append(result)
        study.base.near(*records)
