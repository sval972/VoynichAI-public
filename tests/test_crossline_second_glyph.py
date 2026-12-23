"""Owned controls for the delayed cross-line glyph comparison."""

import json
import unittest

from tools import E1268 as study


def fixture(groups):
    geometry, frame, split, folds = [], [], {}, {}
    for g in range(groups):
        group, page = f'f{100+g}', f'f{100+g}r'
        split[group], folds[group] = dict(split='train', pages=[page]), g % 5
        for n in range(1, 12):
            row = dict(locus=f'{page}.{n}', page=page, group=group, fold=g % 5, source_index=g*11+n)
            predecessor = f'{page}.{n-1}' if n > 1 else None
            geometry.append(dict(row, analysis_role='train', predecessor_locus=predecessor))
            frame.append(dict(row, line=('ao' if n % 2 else 'ae') + (' oy' if n % 2 else ' or')))
    return geometry, frame, split, folds


class CrossLineSecondGlyphTests(unittest.TestCase):
    def test_geometry_checks_identity_and_does_not_bridge(self):
        geometry, frame, split, folds = fixture(1)
        del frame[2]
        for audit in (False, True):
            result, cases = study.prepare(geometry, frame, split, folds, audit)
            self.assertEqual(len(cases), 8)
            self.assertEqual(result['geometry_only'], ['f100r.3'])
            self.assertNotIn('f100r.4', [r['locus'] for r in cases])
        frame[0]['source_index'] += 1
        with self.assertRaises(AssertionError):
            study.prepare(geometry, frame, split, folds, False)

    def test_page_excludes_actual_donor_includes_singleton_start(self):
        geometry, frame, split, folds = fixture(1)
        frame[1]['line'] = 'a or'
        result, cases = study.prepare(geometry, frame, split, folds, False)
        self.assertEqual(len(cases), 9)
        singleton, after = result['ledger'][:2]
        self.assertEqual(singleton['target'], None)
        self.assertEqual((after['other_y'], after['other_links']), (5, 9))
        self.assertEqual((singleton['other_y'], singleton['other_links']), (4, 9))

    def test_holdout_fold_does_not_affect_its_model(self):
        geometry, frame, split, folds = fixture(5)
        _, cases = study.prepare(geometry, frame, split, folds, False)
        changed = [dict(r, target='m') if r['fold'] == 2 else r for r in cases]
        actual = study.fit(cases, False)
        self.assertEqual(study.fit(changed, True)[2], actual[2])
        self.assertNotEqual(study.fit(changed, True)[1], actual[1])
        self.assertEqual(actual, study.fit(cases, True))

    def test_exact_vectors_and_absent_page_donors(self):
        geometry, frame, split, folds = fixture(5)
        _, cases = study.prepare(geometry, frame, split, folds, False)
        row = dict(cases[0], other_links=0, other_y=0)
        counts = study.fit(cases, False)[row['fold']]
        vectors = study.probabilities(row, counts, False)
        self.assertEqual(vectors, study.probabilities(row, counts, True))
        self.assertEqual(vectors[1], vectors[2])
        self.assertNotEqual(vectors[0], vectors[2])
        self.assertEqual([sum(v) for v in vectors], [1, 1, 1])

    def check_pipeline(self, groups, expected):
        geometry, frame, split, folds = fixture(groups)
        run = lambda audit: study.run(audit, lambda _: (geometry, frame), split, folds,
                                      dict.fromkeys(study.base.VIEWS, 10*groups), lambda: None)
        result, audited = run(False), run(True)
        self.assertEqual(result['outcome'], expected)
        study.base.near(audited, json.loads(json.dumps(result)))
        p = study.receipt(result, False, {'owned-producer': 'digest'}, ['owned'], 0.)
        a = study.receipt(audited, True, {'owned-auditor': 'digest'}, ['owned'], 0.)
        self.assertEqual(p['status'], 'COMPLETE')
        self.assertEqual(a['status'], 'AUDIT_PASS')
        for key in ('outcome', 'support', 'summaries'):
            study.base.near(a[key], json.loads(json.dumps(p))[key])
        return result

    def test_full_positive_control_and_receipt(self):
        self.check_pipeline(16, 'NEAR_SECOND_GLYPH_ADVANTAGE')

    def test_full_gate_failure_and_receipt(self):
        result = self.check_pipeline(2, 'UNASSESSABLE_SUPPORT')
        self.assertFalse(result['summaries'])
        self.assertTrue(all('scored' not in r for r in result['results'].values()))
