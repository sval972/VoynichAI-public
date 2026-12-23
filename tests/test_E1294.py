import hashlib
import json
import unittest

import numpy as np

from tools import E1294 as study


class FlankLineTests(unittest.TestCase):
    def test_matched_pools_from_the_two_audited_flanks(self):
        frame = [dict(source_index=10*i, locus=f'f0r.{i}', page='f0r', group='f0', fold=0, line=text)
                 for i, text in enumerate(('aaa aao aay', 'ooo aya', 'oya oa'), 1)]
        geometry = [dict({k: row[k] for k in study.geometry.IDENTITY}, analysis_role='train',
                         predecessor_locus=f'f0r.{i}' if i else None) for i, row in enumerate(frame)]
        rows, _ = study.base.project(frame, False)
        for row in rows:
            events = row.pop('events')
            digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
            row.update(events=len(events), event_sha256=digest)
        aged = {'rows': rows}
        split, folds = {'f0': {'split': 'train', 'pages': ['f0r']}}, {'f0': 0}
        a, b = [study.prepare(frame, geometry, aged, split, folds, (2, 1, 1), audit, lambda: None)
                for audit in (False, True)]
        self.assertEqual(a, b)
        result, cases = a
        self.assertFalse(result['support']['passes'])
        entry, target, context, donors = cases[0]
        self.assertEqual((entry['locus'], target, context), ('f0r.2', tuple('aya'), 'o'))
        self.assertEqual(entry['pool_sizes'], [3, 1])
        self.assertEqual(entry['matched_size'], 1)
        self.assertEqual(donors['following'], [tuple('oya')])
        donor_index = entry['donor_indices']['preceding'][0]
        self.assertEqual(donors['preceding'], [tuple(frame[0]['line'].split()[donor_index])])
        self.assertEqual(study.ranked_pools([tuple('aaa'), tuple('aao')], 'owned')[3][0][0],
                         study.ranked_pools([tuple('aaa'), tuple('aaa')], 'owned')[3][0][0])

    def test_direction_reverses_when_donors_swap(self):
        v = len(study.base.UNITS)
        shape = (v+1, v+1, v)
        tables = np.full((3, *shape), 1/v).tolist()
        visits = np.zeros(shape, dtype=int).tolist()
        original = {'folds': {str(i): dict(groups=[], visits=visits, stops=visits, tables=tables) for i in range(5)}}
        counts = np.zeros((len(study.mass.spaces.position.AGES), v, v, v), dtype=int).tolist()
        aged = {'fits': {str(i): dict(groups=[], counts=counts) for i in range(5)}}
        a, b = tuple('aao'), tuple('ooo')
        results = []
        for near, far, audit in ((a, b, False), (b, a, True)):
            cases = [(dict(fold=0, group='owned', length=3), tuple('aaa'), 'o',
                      {'preceding': [near], 'following': [far]})]
            summary = study.evaluate({}, cases, original, aged, audit, 0, lambda: None)
            results.append(summary['preceding_minus_following']['mean'])
        self.assertAlmostEqual(results[0], -results[1])
        self.assertAlmostEqual(results[0], 1.)

    def test_decision_gate(self):
        self.assertEqual(study.decide({}), 'UNASSESSABLE_FLANK_SUPPORT')
        for values, expected in (((.03, .01, .05), 'PRECEDING_ADVANTAGE'),
                                 ((-.03, -.05, -.01), 'FOLLOWING_ADVANTAGE'),
                                 ((0., -.01, .01), 'WITHIN_DIRECTION_MARGIN')):
            outcome = dict(preceding_minus_following=dict(zip(('mean', 'low', 'high'), values)))
            self.assertEqual(study.decide(dict(ZL=outcome, IT=outcome)), expected)


if __name__ == '__main__':
    unittest.main()
