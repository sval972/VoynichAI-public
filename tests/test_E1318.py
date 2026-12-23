import json
import unittest

from tools import E1318 as study


def fixture(separate):
    groups = []
    for f in range(5):
        for i, cell in enumerate(('A', 'A', 'B', 'B')):
            shape = cell if separate else 'A'
            groups.append(dict(fold=f, group=f'f{10*f+i}', annotation=cell, cell=cell,
                               lines=1, observed_words=4,
                               lengths=dict(A=-2. if shape == 'A' else -2.1, B=-2. if shape == 'B' else -2.1),
                               spelling=dict(A=-4. if cell == 'A' else -13., B=-4. if cell == 'B' else -13.)))
    return groups, dict.fromkeys(map(str, range(5)), '1/2')


class LengthCohortTests(unittest.TestCase):
    def test_prior_ties_and_annotation_invariance(self):
        self.assertEqual(study.length_bin(dict(A=-2., B=-2.), '1/2'), 'A')
        self.assertEqual(study.length_bin(dict(A=-2., B=-2.), '1/4'), 'B')
        rows, priors = fixture(True)
        a, _ = study.prepare(rows, priors)
        b, _ = study.prepare([dict(r, annotation=None, cell='other', spelling=dict(A=-100., B=-10.))
                              for r in rows], priors)
        self.assertEqual([r['length_bin'] for r in a], [r['length_bin'] for r in b])

    def test_one_bin_is_common_and_matching_partition_is_identical(self):
        for separate in (False, True):
            groups, priors = fixture(separate)
            rows, support = study.prepare(groups, priors)
            self.assertEqual(support['divided_folds'], 5 if separate else 0)
            contrasts = study.contrasts(rows, priors, False)
            self.assertAlmostEqual(contrasts['annotated_length' if separate else 'length_common'], 0.)

    def test_bootstrap_and_scored_json_round_trip(self):
        groups, priors = fixture(True)
        rows, _ = study.prepare(groups, priors)
        a, b = [study.summarize(rows, priors, 6, audit) for audit in (False, True)]
        study.io.near(b, json.loads(json.dumps(a)), 'paired length score')
        self.assertEqual(study.decide({v:a['summary'] for v in study.VIEWS}),
                         'LENGTH_PARTITION_SUFFICIENT_AT_MARGIN')


if __name__ == '__main__':
    unittest.main()
