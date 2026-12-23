import json
import math
import unittest
from itertools import product
from unittest.mock import patch

from tools import E1319 as study


class AnchorTests(unittest.TestCase):
    def test_fixed_anchor_selection_and_duplicate_rejection(self):
        rows = [dict(group='g', fold=0, source_index=i, observed_words=3,
                     analysis_role='train', actual_glyphs_or_firstword_supplied=False)
                for i in (4, 2, 3)]
        groups = [dict(group='g', fold=0, lines=3, observed_words=9)]
        with patch.dict(study.prior.EXPECTED, {'ZL_EVA': (3, 1)}):
            self.assertEqual(study.choose_anchors({'rows': rows}, groups, 'ZL_EVA')['g']['source_index'], 2)
            with self.assertRaises(AssertionError):
                study.choose_anchors({'rows': [rows[0], rows[0], rows[1]]}, groups, 'ZL_EVA')

    def test_conditional_laws_normalize_given_a_fixed_anchor(self):
        den = [.3, .6]
        choices = [[.12, .18], [.48, .12]]
        priors = {'0': '1/3'}
        for audit in (False, True):
            for model in study.MODELS:
                probabilities = []
                for a, b in product(range(2), repeat=2):
                    rows = [dict(fold=0, anchor_bin='A', length_bin='B', cell=str(i),
                                 condition=dict(zip(('A', 'B'), map(math.log, den))),
                                 spelling=dict(A=math.log(choices[0][j]), B=math.log(choices[1][j])))
                            for i, j in enumerate((a, b))]
                    probabilities.append(math.exp(study.conditional(rows, priors, model, audit)))
                self.assertAlmostEqual(sum(probabilities), 1.)

    def test_calibration_word_count_and_singleton_identity(self):
        group = dict(lines=1, observed_words=4, spelling=dict(A=-5., B=-9.), lengths=dict(A=-2., B=-1.))
        r = study.calibrated(group, {'source_index': 1}, 4, group['spelling'], group['lengths'], '1/2')
        self.assertEqual(r['scored_words'], 0)
        self.assertEqual(r['condition'], r['spelling'])
        self.assertEqual((r['length_bin'], r['anchor_bin']), ('B', 'A'))
        r.update(fold=0, cell='B')
        for model in study.MODELS:
            self.assertEqual(study.conditional([r], {'0': '1/2'}, model, True), 0.)

    def test_two_mixture_paths_and_bootstrap_round_trip(self):
        priors = dict.fromkeys(map(str, range(5)), '1/2')
        rows = [dict(fold=f, group=f'{f}.{i}', cell='A' if i%2 else 'B', length_bin='B',
                     anchor_bin='A' if i%2 else 'B', scored_words=2,
                     condition=dict(A=-4., B=-5.), spelling=dict(A=-6.-i, B=-9.+i))
                for f in range(5) for i in range(3)]
        a, b = [study.summarize(rows, priors, 17, audit) for audit in (False, True)]
        study.io.near(b, json.loads(json.dumps(a)), 'anchor round trip')


if __name__ == '__main__':
    unittest.main()
