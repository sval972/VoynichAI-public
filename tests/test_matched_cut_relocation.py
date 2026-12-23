"""Owned geometry and predictive checks for one-cut relocation."""

from collections import defaultdict
from math import exp, prod
import json
from statistics import mean
import unittest

from tools import E1278 as study


def fixture(n):
    rows = []
    for j in range(n):
        g = j % 20
        group, page = f'f{100+g}', f'f{100+g}r'
        text = 'ae oe oar oar ae' if j % 3 == 0 else 'ae oe oar aa ae'
        rows.append(dict(source_index=j, locus=f'{page}.{j//20+1}', page=page, group=group, fold=g % 5,
                         line=text))
    return rows


class MatchedCutRelocationTests(unittest.TestCase):
    def test_geometry_moves_exactly_one_cut(self):
        lengths = [2, 3, 5, 5, 4, 2]
        forward = list(study.relocations(lengths, False))
        self.assertEqual(forward, list(study.relocations(lengths, True)))
        self.assertEqual(len(forward), 3)
        self.assertEqual(forward[0]['alternative_lengths'], [2, 5, 3, 5, 4, 2])
        self.assertEqual(forward[1], dict(pair_index=2, recorded=10, relocated=None))
        self.assertEqual(forward[2]['alternative_lengths'], [2, 3, 5, 4, 5, 2])
        weights = {'first': [2, 4], 'last': [2, 3], 'interior': [2, 6, 11, 3, 8]}
        def mass(ls):
            return prod(weights[r][n-1] for r, n in zip(study.local.length.roles(ls), ls, strict=True))
        self.assertEqual(mass(lengths), mass(forward[2]['alternative_lengths']))
        self.assertEqual(list(study.relocations([1, 2, 3], True)), [])

    def test_binary_probabilities_and_uniform_reference(self):
        self.assertEqual(study.binary_score(0), (-1, -1))
        for r in (-100, -3, 1, 10, 100):
            a, b = study.binary_score(r)
            self.assertAlmostEqual(2**a+2**b, 1)
            self.assertAlmostEqual(a-b, r/study.prior.LOG2)
            self.assertAlmostEqual(2**a, 1/(1+exp(-r)))

    def verify_pipeline(self, n):
        rows = fixture(n)
        args = (lambda _: rows, lambda: None, (n, 0, 0))
        p, a = [study.run(audit, *args) for audit in (False, True)]
        study.base.near(a, json.loads(json.dumps(p)))
        rp = study.receipt(p, False, {'owned-producer': 'digest'}, ['owned'], 0.)
        ra = study.receipt(a, True, {'owned-auditor': 'digest'}, ['owned'], 0.)
        self.assertEqual(rp['status'], 'COMPLETE')
        self.assertEqual(ra['status'], 'AUDIT_PASS')
        for k in ('outcome', 'support', 'summaries'):
            study.base.near(ra[k], json.loads(json.dumps(rp))[k])
        return p

    def test_pipeline_keeps_both_directions_of_swap(self):
        r = self.verify_pipeline(160)['results']['paired']
        self.assertEqual(r['support']['pairs'], 266)
        self.assertEqual(len(r['scored']), 160)
        groups = defaultdict(list)
        for row in r['scored']:
            self.assertNotIn(row['group'], r['fits'][row['fold']]['groups'])
            groups[row['group']].append(mean(p['metrics']['word_local'] for p in row['pairs']))
            for pair in row['pairs']:
                m = pair['metrics']
                self.assertAlmostEqual(m['word_local']+m['local_uniform'], m['word_uniform'])
        self.assertAlmostEqual(mean(map(mean, groups.values())), r['contrasts']['word_local']['summary']['mean'])

    def test_insufficient_lines_refuses_scores(self):
        p = self.verify_pipeline(40)
        self.assertEqual(p['outcome'], 'UNASSESSABLE_RELOCATION_SUPPORT')
        self.assertFalse(p['summaries'])
