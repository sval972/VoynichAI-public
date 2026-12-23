"""Owned normalization and pipeline controls for matched reuse mass."""

from math import log2
import json
import unittest

import numpy as np

from tools import E1198, E1282 as study


def fixture(groups):
    frame = []
    for g in range(groups):
        group, page = f'f{100+g}', f'f{100+g}r'
        for n in range(8):
            frame.append(dict(source_index=len(frame), locus=f'{page}.{n+1}', page=page, group=group,
                              fold=g % 5, line='ao eo ao ao ao or ao'))
    lines, _ = study.base.project(frame, False)
    built = E1198.fit(lines, False)
    rows = [E1198.score(row, built, False) for row in lines]
    size = len(study.base.UNITS)
    cube = np.full((size+1, size+1, size), 1/size)
    zeros = np.zeros(cube.shape, dtype=int)
    original, aged = {}, {}
    for fold in range(5):
        others = sorted({r['group'] for r in frame if r['fold'] != fold})
        original[str(fold)] = dict(groups=others, visits=zeros, stops=zeros, tables=[cube]*3)
        aged[str(fold)] = dict(groups=others, counts=np.zeros((5, size, size, size), dtype=int))
    return frame, dict(folds=original), dict(rows=rows, fits=aged)


class CountWeightedReuseTests(unittest.TestCase):
    def test_prefix_uses_only_earlier_words(self):
        a, b, c = ('a',), ('b',), ('c',)
        words = [a, b, a, c, a]
        result = list(study.prefix_targets(words, False))
        self.assertEqual(result, list(study.prefix_targets(words, True)))
        self.assertEqual(result, [(3, c, 'a', {a: 2, b: 1}), (4, a, 'c', {a: 2, b: 1, c: 1})])

    def test_exact_common_seen_mass_with_different_allocations(self):
        prefix = {'a': 3, 'b': 1}
        base = {'a': .2, 'b': .5, 'c': .3}
        score = lambda word, audit: study.allocation(word, prefix, lambda x: log2(base[x]), audit)
        for audit in (False, True):
            rows = {word: score(word, audit) for word in base}
            for model in study.MODELS:
                seen = sum(2**rows[w]['logs'][model] for w in prefix)
                self.assertAlmostEqual(seen, rows['a']['seen_probability'])
                self.assertAlmostEqual(sum(2**r['logs'][model] for r in rows.values()), 1.)
            self.assertGreater(rows['a']['logs']['count'], rows['a']['logs']['type'])
            self.assertGreater(rows['b']['logs']['lex'], rows['b']['logs']['type'])
            self.assertEqual(len(set(rows['c']['logs'].values())), 1)

    def pipeline(self, groups):
        owned = fixture(groups)
        p, a = [study.run(audit, lambda _: owned, lambda: None) for audit in (False, True)]
        study.base.near(a, json.loads(json.dumps(p)))
        rp = study.receipt(p, False, {'owned-producer': 'digest'}, ['owned'], 0.)
        ra = study.receipt(a, True, {'owned-auditor': 'digest'}, ['owned'], 0.)
        self.assertEqual(rp['status'], 'COMPLETE')
        self.assertEqual(ra['status'], 'AUDIT_PASS')
        for k in ('outcome', 'support', 'summaries'):
            study.base.near(ra[k], json.loads(json.dumps(rp))[k])
        return p

    def test_count_reinforcement_and_native_schema(self):
        p = self.pipeline(16)
        self.assertEqual(p['outcome'], 'COUNT_REUSE_ADVANTAGE')
        for r in p['results'].values():
            self.assertEqual(len(r['scored']), r['support']['targets'])

    def test_support_refuses_probability_scores(self):
        p = self.pipeline(4)
        self.assertEqual(p['outcome'], 'UNASSESSABLE_REUSE_SUPPORT')
        self.assertFalse(p['summaries'])
