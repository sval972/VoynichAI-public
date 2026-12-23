import unittest

import numpy as np

from tools import E1215 as study


class WordEdgeTransportTests(unittest.TestCase):
    def test_exact_fourfold_recovery_and_rejection(self):
        held = np.arange(30).reshape(5, 2, 3)
        expected = held.sum(axis=0)
        folded = expected - held
        np.testing.assert_array_equal(study.recover(folded), expected)
        folded[0, 0, 0] += 1
        with self.assertRaises(AssertionError):
            study.recover(folded)

    def test_transported_targets_match_native_definition(self):
        for length in range(1, 16):
            word = ['a', 'o', 'y'] * 5
            word = word[:length]
            raw = list(study.base.events([('k',), tuple(word)]))
            expected = [(cell, a, b) for cell, a, b in study.edge.clocks(raw, False)
                        if study.edge.matched.eligible(a, b) and a != b]
            for audit in (False, True):
                self.assertEqual(list(study.targets([word], audit)), expected)

    def test_identity_and_aggregate_output_without_word_fields(self):
        n = len(study.base.UNITS)
        prior = np.full((n, n, n), 1 / n)
        tables = np.full((2, 5, n, n, n), 1 / n)
        idx = study.address.INDEX
        tables[1, 1, idx['a'], idx['o'], idx['y']] *= 2
        tables[1, 1, idx['a'], idx['o'], idx['e']] = 0
        identity = dict(locus='f1r.10', page='f1r', group='f1', source_index=2)
        words = [('a', 'o', 'y', 'a', 'o', 'y')]
        for audit in (False, True):
            row = study.score_line(identity, words, prior, tables, audit)
            self.assertEqual(set(row), set(identity) | {'glyphs', 'shifted', 'gains'})
            self.assertEqual(row['shifted'], 2)
            self.assertAlmostEqual(row['gains']['start_minus_end'], -1)
            self.assertAlmostEqual(row['gains']['end_minus_pooled'], 1)

    def test_authority_binds_exact_scope_and_both_frozen_models(self):
        grant = dict(sources={'a': 'sha1'}, pages=['f1r'], groups=['f1'], per_study_maximum={'producer': 1})
        models = {'producer.json.gz': 'abc', 'auditor.json.gz': 'def'}
        auth = dict(grant, models=models, status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY', not_a_new_human_reply=True)
        study.check_application(auth, grant, grant, models)
        with self.assertRaises(AssertionError):
            study.check_application(dict(auth, pages=['f1r', 'f1v']), grant, grant, models)
        with self.assertRaises(AssertionError):
            study.check_application(auth, grant, grant, dict(models, extra='z'))
