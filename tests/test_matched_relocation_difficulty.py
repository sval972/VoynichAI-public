"""Owned checks for cross-source relocation matching."""

import json
from statistics import mean
import unittest

from tools import E1281 as study


def fixture(groups):
    native, native_scored, runs, historical = [], [], [], []
    for g in range(groups):
        for cell in range(8):
            a, b = 2+cell, 1
            lengths = [1, a, b, 1]
            gap = 1.25+g*.005
            def score(word, historical):
                suffix = 'ratio' if historical else 'log_ratio'
                w, l = [list(study.prior.binary_score(x*study.prior.prior.LOG2)) for x in (word, gap)]
                return {f'word_{suffix}': word, f'local_{suffix}': gap, 'word_log2': w, 'local_log2': l,
                        'metrics': {'word_local': w[0]-l[0]}}
            loc = f'v{g}.{cell}'
            n = dict(locus=loc, page=f'v{g}', group=f'v{g}', fold=g % 5)
            native.append(dict(n, lengths=lengths, candidates=[dict(pair_index=1, recorded=1+a, relocated=2)]))
            native_scored.append(dict(n, pairs=[dict(score(1.4, False), pair_index=1)]))
            h = dict(run=f'r{g}.{cell}', page=f'p{g}', fold=g % 5)
            runs.append(dict(h, lengths=dict.fromkeys(('facs', 'dipl'), lengths), paired=[1]))
            historical.append(dict(h, readings={r: [dict(score(w, True), index=1, recorded=1+a, moved=2)]
                                                for r, w in (('facs', 3.), ('dipl', 3.5))}))
    n_summary = mean(row['pairs'][0]['metrics']['word_local'] for row in native_scored)
    h_summary = {r: dict(word_local=dict(mean=mean(row['readings'][r][0]['metrics']['word_local']
                                                for row in historical))) for r in ('facs', 'dipl')}
    source = dict(results={'paired': dict(agreed_lines=native, scored=native_scored,
                                           support=dict(pairs=len(native), lines=len(native), groups=groups))},
                  summaries={'word_local': {'mean': n_summary}})
    history = dict(run_ledger=runs, scored=historical, summaries=h_summary,
                   support=dict(pairs=len(runs), query_runs=len(runs), pages=groups))
    return source, history


class MatchedDifficultyTests(unittest.TestCase):
    def test_signed_bins_preserve_local_preference_and_boundaries(self):
        self.assertEqual([study.margin_bin(x) for x in (-1.1, -.9999999999, -.1, 0., .99, 1.0000000001)],
                         [-2, -1, -1, 0, 0, 1])

    def test_nested_pair_weights_sum_to_one_per_group(self):
        rows = [('g', [((2, 1, 0), 1.)]), ('g', [((2, 1, 0), 2.), ((3, 1, 0), 3.)]),
                ('h', [((3, 1, 0), 4.)])]
        a, b = [study.aggregate(rows, audit) for audit in (False, True)]
        self.assertEqual(a, b)
        self.assertEqual(a[0][(2, 1, 0)]['g'], (2, .75, 1.))
        self.assertEqual(a[0][(3, 1, 0)]['g'], (1, .25, .75))

    def pipeline(self, groups):
        inputs = fixture(groups)
        p, a = [study.run(*inputs, audit, lambda: None) for audit in (False, True)]
        study.base.near(a, json.loads(json.dumps(p)))
        rp = study.receipt(p, False, {'owned-producer': 'digest'}, ['owned'], 0.)
        ra = study.receipt(a, True, {'owned-auditor': 'digest'}, ['owned'], 0.)
        self.assertEqual(rp['status'], 'COMPLETE')
        self.assertEqual(ra['status'], 'AUDIT_PASS')
        for k in ('outcome', 'support', 'summaries'):
            study.base.near(ra[k], json.loads(json.dumps(rp))[k])
        return p

    def test_shared_support_and_paired_draws(self):
        p = self.pipeline(32)
        self.assertEqual(p['outcome'], 'HISTORICAL_RESIDUAL')
        self.assertEqual(p['results']['matched']['support']['cells'], 8)
        self.assertEqual(p['results']['matched']['support']['pairs']['native'], 256)
        self.assertEqual(len(p['results']['matched']['draws']['dipl']), 2000)

    def test_support_failure_emits_no_effect(self):
        p = self.pipeline(8)
        self.assertEqual(p['outcome'], 'UNASSESSABLE_RELOCATION_OVERLAP')
        self.assertFalse(p['summaries'])
