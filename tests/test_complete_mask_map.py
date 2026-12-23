import itertools
import unittest
from fractions import Fraction

import numpy as np

from tools import E1238 as study
from tests.test_directional_age import projected
from tests.test_unspaced_line_no_opening import model_fixture


class CompleteMaskMAPTests(unittest.TestCase):
    def test_best_and_runner_match_complete_mask_enumeration(self):
        rng = np.random.default_rng(1238)
        segments = np.log(rng.uniform(.05, .9, (7, 4)))
        for audit in (False, True):
            paths = study.lattice_paths(segments, audit)
            total = paths[0]
            counts = np.log([.1, .2, .2, .3, .2])
            wanted = []
            for count in range(3, 8):
                for cuts in itertools.combinations(range(1, 7), count-1):
                    bounds = (0, *cuts, 7)
                    if any(b-a > 4 for a, b in zip(bounds, bounds[1:])):
                        continue
                    joint = sum(segments[a, b-a-1] for a, b in zip(bounds, bounds[1:]))
                    wanted.append((joint + counts[count-3]-total[count], list(cuts)))
            wanted.sort(reverse=True)
            actual = study.complete_decode(paths, counts, audit)
            self.assertEqual(actual['cuts'], wanted[0][1])
            self.assertAlmostEqual(actual['log_top']*np.log(2), wanted[0][0])
            self.assertAlmostEqual(actual['log_runner']*np.log(2), wanted[1][0])

    def test_ties_and_reverse_reflection(self):
        segments = np.zeros((4, 4))
        for audit in (False, True):
            actual = study.complete_decode(study.lattice_paths(segments, audit), np.log([.9, .1]), audit)
            self.assertTrue(actual['tied'])
            self.assertIsNone(actual['cuts'])
        self.assertEqual(study.recorded_coordinates([1, 3, 6], 8, True), [2, 5, 7])

    def test_leaf_decoding_rebuilds_archived_mask_and_likelihood(self):
        model = model_fixture()
        results = []
        for audit in (False, True):
            records, archive_inputs = [], []
            for j, words in enumerate(([['q'], ['cfh'], ['q']], [['cfh', 'q'], ['cfh'], ['q'], ['cfh']])):
                forward = projected(words)
                reverse = projected([word[::-1] for word in words[::-1]])
                scans = forward, reverse, forward, reverse
                fits, scores = [], []
                for line in scans:
                    table = study.segment_table(line['glyphs'], model, audit)
                    fits.append((table, study.lattice_paths(table, audit)))
                    scores.append(study.masks.unrestricted_and_fixed(line, model, audit))
                full, fixed = zip(*scores, strict=True)
                archive_inputs.append(dict(spectra=np.stack(full), fixed=fixed, count=len(words)-1))
                true = np.cumsum([len(word) for word in words])[:-1].tolist()
                records.append(dict(identity=dict(source_index=j), true=true, fits=fits))
            old = study.masks.posterior_components(archive_inputs, Fraction(1), audit, lambda: None)
            decoded = study.score_leaf(records, Fraction(1), old, audit)
            self.assertTrue(all(d['exact'] for d in decoded[0]['predictions'].values()))
            results.append(decoded)
        study.base.near(*results)
