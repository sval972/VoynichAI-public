"""Owned controls for the paired boundary study."""

import json
import unittest

from tests.test_crossline_second_glyph import fixture
from tools import E1270 as study


def population(groups, words='ao ae'):
    geometry, frame, split, folds = fixture(groups)
    for row in frame:
        row['line'] = words
    return geometry, frame, split, folds


class BoundaryGlyphTests(unittest.TestCase):
    def test_each_role_uses_its_actual_predecessor(self):
        geometry, frame, split, folds = population(1)
        frame[0]['line'] = 'ay'
        frame[1]['line'] = 'aor che'
        frame[2]['line'] = 'a'
        result = study.prepare(geometry, frame, split, folds, False)
        targets = result['ledger'][0]['targets']
        self.assertEqual(targets, [
            dict(role='break', context=[True, 'a', 3], glyph='o'),
            dict(role='space', context=[False, 'ch', 2], glyph='e'),
        ])
        self.assertEqual(result['ledger'][1]['targets'], [])
        self.assertEqual(len(result['ledger']), 10)
        self.assertEqual(result, study.prepare(geometry, frame, split, folds, True))

    def test_held_fold_and_exact_laws(self):
        geometry, frame, split, folds = population(6)
        rows = study.prepare(geometry, frame, split, folds, False)['ledger']
        fits = study.fit(rows, False)
        self.assertEqual(fits, study.fit(rows, True))
        target = rows[0]['targets'][0]
        self.assertEqual(study.laws(target, fits[0], False), study.laws(target, fits[0], True))
        visits, pooled, role = study.laws(target, fits[0], False)
        self.assertEqual(visits, [40, 40])
        self.assertEqual(sum(pooled), sum(role))
        self.assertEqual(sum(role), 1)
        target['glyph'] = 'i'
        self.assertEqual(study.fit(rows, True)[0], fits[0])
        self.assertNotEqual(study.fit(rows, True)[1], fits[1])

    def check_pipeline(self, words, outcome):
        geometry, frame, split, folds = population(16, words)
        run = lambda audit: study.run(audit, lambda _: (geometry, frame), split, folds,
                                      dict.fromkeys(study.base.VIEWS, 160), lambda: None)
        result, audited = run(False), run(True)
        self.assertEqual(result['outcome'], outcome)
        study.base.near(audited, json.loads(json.dumps(result)))
        p = study.receipt(result, False, {'owned-producer': 'digest'}, ['owned'], 0.)
        a = study.receipt(audited, True, {'owned-auditor': 'digest'}, ['owned'], 0.)
        self.assertEqual(p['status'], 'COMPLETE')
        self.assertEqual(a['status'], 'AUDIT_PASS')
        for key in ('outcome', 'support', 'summaries'):
            study.base.near(a[key], json.loads(json.dumps(p))[key])
        return result

    def test_role_signal_and_balanced_scores(self):
        result = self.check_pipeline('ao ae', 'SEPARATE_ADVANTAGE')
        for r in result['results'].values():
            self.assertEqual(r['support']['pairs'], 160)
            self.assertTrue(all({'break', 'space'} <= row.keys() for row in r['scored']))

    def test_absent_context_overlap_gates_every_score(self):
        result = self.check_pipeline('ao oe', 'UNASSESSABLE_BREAK_SUPPORT')
        self.assertEqual(result['summaries'], {})
        for r in result['results'].values():
            self.assertEqual(r['support']['pairs'], 0)
            self.assertEqual(r['support']['eligible'], 160)
