"""Owned checks for the aligned historical cut relocation control."""

import json
import unittest

import numpy as np

from tests.test_historical_retention import encoded, row
from tools import E1280 as study


def fixture(n):
    alignment, runs = [], []
    for i in range(n):
        page, line = f'p{i}', f'p{i}.l1'
        forms = [row(len(alignment)+j, page, line, word)
                 for j, word in enumerate(('o', 'aoa', 'ae', 't'))]
        alignment.extend(forms)
        runs.append(dict(run_id=f'run{i}', page_event_path=page, line_event_path=line,
                         record_ids=[word['record_id'] for word in forms]))
    return encoded(alignment), encoded(runs)


class HistoricalCutRelocationTests(unittest.TestCase):
    def test_sparse_ratio_matches_dense_full_mask(self):
        words = [('o',), ('a', 'o', 'a'), ('a', 'e'), ('t',)]
        model = study.fit_word([words], True)
        alphabet, visits, stops, _ = model
        units = sorted(alphabet)
        size = len(units)
        index = {g: i for i, g in enumerate([*units, study.base.SPACE])}
        shape = (size+1, size+1, size)
        counts, ends = np.zeros(shape), np.zeros(shape)
        for cell, n in visits.items():
            address = tuple(index[g] for g in cell)
            counts[address], ends[address] = n, stops[cell]
        full = (counts+.5)/(counts.sum(axis=2, keepdims=True)+.5*size)
        hazard = (ends+.5)/(counts+1)
        glyphs = [index[g] for w in words for g in w]
        fixed = study.native.prior.masks.fixed_mask_log
        recorded = fixed(glyphs, [1, 3, 2, 1], full, hazard, study.CAP, True)
        alternative = fixed(glyphs, [1, 2, 3, 1], full, hazard, study.CAP, True)
        for audit in (False, True):
            scored = study.score(words, 1, model, study.fit_gap([words], audit), audit)
            self.assertAlmostEqual(scored['word_ratio']*study.native.prior.LOG2, recorded-alternative)
            self.assertEqual((scored['recorded'], scored['moved']), (4, 3))

    def test_unseen_unit_does_not_change_geometry(self):
        words = [('o',), ('a', 'o', 'a'), ('a', 'e'), ('t',)]
        model = study.fit_word([words], False)
        self.assertNotIn('ℵ', model[0])
        a = [words[0], ('a', 'ℵ', 'a'), *words[2:]]
        b = [words[0], ('a', study.UNK, 'a'), *words[2:]]
        self.assertEqual(study.score(a, 1, model, study.fit_gap([words], False), False),
                         study.score(b, 1, model, study.fit_gap([words], False), False))

    def verify(self, n):
        args = (*fixture(n),)
        p, a = [study.run(*args, audit, lambda: None, False) for audit in (False, True)]
        study.base.near(a, json.loads(json.dumps(p)))
        rp = study.receipt(p, False, {'owned-producer': 'digest'}, ['owned'], {}, 0.)
        ra = study.receipt(a, True, {'owned-auditor': 'digest'}, ['owned'], {}, 0.)
        self.assertEqual(rp['status'], 'COMPLETE')
        self.assertEqual(ra['status'], 'AUDIT_PASS')
        for k in ('outcome', 'support', 'summaries'):
            study.base.near(ra[k], json.loads(json.dumps(rp))[k])
        return p

    def test_known_aligned_control_runs_full_pipeline(self):
        p = self.verify(170)
        self.assertEqual(p['support']['pairs'], 170)
        self.assertEqual(p['outcome'], 'NEAR_CEILING')
        for row in p['scored']:
            self.assertNotIn(row['page'], p['fits'][row['fold']]['pages'])

    def test_low_support_retains_geometry_only(self):
        p = self.verify(10)
        self.assertEqual(p['outcome'], 'UNASSESSABLE_HISTORICAL_RELOCATION')
        self.assertEqual(p['summaries'], {})
