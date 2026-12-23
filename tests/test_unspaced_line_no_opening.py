import hashlib
import itertools
import json
import math
import unittest
from unittest.mock import patch

import numpy as np

from tools import E1205, E1228 as study


def model_fixture():
    space = study.address.INDEX[study.base.SPACE]
    full = np.zeros((space + 1, space + 1, space))
    full[..., 0], full[..., 1] = .4, .6
    full[::2, space, 0], full[::2, space, 1] = .7, .3
    hazard = np.full_like(full, .3)
    hazard[::2, space, 0] = .6
    hybrid = full.copy()
    ages = {age: full.copy() for age in study.spaces.position.AGES}
    for age in ages:
        ages[age][..., 0], ages[age][..., 1] = .25, .75
    return hybrid, full, ages, hazard


class UnspacedLineTests(unittest.TestCase):
    def test_codebook_round_trips_on_every_triple(self):
        self.assertEqual(study.codebook_check()['size'], 23)
        for units in itertools.product(study.base.UNITS, repeat=3):
            stream = ''.join(units)
            for audit in (False, True):
                self.assertEqual(study.decode_stream(stream, audit), list(units))

    def test_opening_is_normalized_and_averages_the_joint_law(self):
        model = model_fixture()
        _, full, _, hazard = model
        space = study.address.INDEX[study.base.SPACE]
        with patch.object(study.base, 'AGE_CAP', 8):
            for audit in (False, True):
                total = 0.
                for size in range(1, 9):
                    for word in itertools.product(range(2), repeat=size):
                        cont, stop = study.spaces.weights(word, 0, *model)
                        actual = math.exp(study.opening_weights(word, model, cont, stop, audit)[size-1])
                        prior = []
                        for previous in range(space):
                            context = previous, space
                            probability = 1.
                            for i, glyph in enumerate(word):
                                address = (*context, glyph)
                                stop_rate = hazard[address] if i < 7 else 1.
                                probability *= full[address] * (stop_rate if i == size-1 else 1-stop_rate)
                                context = context[1], glyph
                            prior.append(probability)
                        self.assertAlmostEqual(actual, math.fsum(prior)/space, places=14)
                        total += actual
                self.assertAlmostEqual(total, 1., places=13)

    def test_all_cuts_and_counts_match_explicit_enumeration(self):
        n, cap = 7, 3
        rng = np.random.default_rng(12)
        cont, stop = rng.uniform(.1, .5, size=(2, n, 2, cap))
        opening = np.array([.1, .17, .15])
        expected = np.zeros((cap, n-1, 2))
        for count in range(2, n):
            for cuts in itertools.combinations(range(1, n), count):
                if cuts[0] > cap:
                    continue
                segments = list(zip(cuts, (*cuts[1:], n)))
                if any(end-start > cap for start, end in segments):
                    continue
                for m in range(2):
                    mass = opening[cuts[0]-1]
                    for start, end in segments:
                        mass *= stop[end-1, m, end-start-1]
                        mass *= math.prod(cont[i, m, i-start] for i in range(start, end-1))
                    expected[cuts[0]-1, count-2, m] += mass
        for audit in (False, True):
            weights = study.segments(cont, stop, audit)
            if audit:
                full, restricted = study.suffix_spectra(weights, np.log(opening))
                np.testing.assert_allclose(np.exp(restricted), expected, rtol=1e-13, atol=0)
            else:
                full = study.prefix_spectrum(weights, np.log(opening))
                for first in range(cap):
                    fixed = np.full(cap, -np.inf)
                    fixed[first] = math.log(opening[first])
                    np.testing.assert_allclose(np.exp(study.prefix_spectrum(weights, fixed)),
                                               expected[first].T, rtol=1e-13, atol=0)
            np.testing.assert_allclose(np.exp(full), expected.sum(axis=0).T, rtol=1e-13, atol=0)

    def test_fit_and_archive_join_through_group_scoring(self):
        model = model_fixture()
        frame, rows, groups = [], [], []
        for fold in range(5):
            group = f'train{fold}'
            text = 'q q cfh q'
            frame.append(dict(source_index=fold, group=group, page=group, locus=group, fold=fold, line=text))
            events = list(study.base.events([['q'], ['q'], ['cfh'], ['q']]))
            digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
            glyphs = [study.address.INDEX[glyph] for glyph in ('q', 'cfh', 'q')]
            coeffs = E1205.spectrum_forward(*study.spaces.weights(glyphs, 0, *model))
            coefficients = [[float(v) if math.isfinite(v) else None for v in row[2:]] for row in coeffs]
            rows.append(dict(source_index=fold, group=group, locus=group, glyphs=3, event_sha256=digest,
                             original_count_audit_only=3, log_coefficients_by_count=coefficients))
            groups.append(dict(group=group, lines=1, glyphs=3, fold=fold))
        original = dict(folds={str(fold): dict(groups=[r['group'] for r in groups if r['fold'] != fold])
                               for fold in range(5)})
        aged = dict(fits={str(fold): {} for fold in range(5)})
        previous = dict(records=rows, groups=groups, excluded=[],
                        count_fits=[dict(fold=fold, mu='1') for fold in range(5)])
        with patch.object(study.spaces, 'frozen_models', return_value=model):
            results = [study.evaluate(study.prepare(frame, previous, audit)[0], original, aged,
                                      previous, 0, audit, lambda: None) for audit in (False, True)]
        study.base.near(*results)
        self.assertEqual(results[0]['totals'], dict(lines=5, groups=5, tail_glyphs=15, glyphs=20))
        self.assertTrue(all(0 < p < 1 for p in results[0]['medians'].values()))
