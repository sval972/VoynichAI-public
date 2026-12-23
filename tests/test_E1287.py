from fractions import Fraction
import hashlib
from itertools import permutations
import json
import unittest

from tools import E1287 as study


class LineVariantInventoryTests(unittest.TestCase):
    def test_pair_probability_matches_full_labeled_permutation(self):
        words = [tuple(w) for w in ('aaa', 'aaa', 'aao', 'ooo', 'oyo')]
        slots = range(len(words))
        draws = list(permutations(slots))
        for lag in (1, 2):
            hits = sum(1 <= sum(a != b for a, b in zip(words[order[2]], words[order[2-lag]])) <= 2
                       for order in draws)
            oracle = Fraction(hits, len(draws))
            self.assertEqual(study.reference(words, False), oracle)
            self.assertEqual(study.reference(words, True), oracle)

    def test_deterministic_buckets_and_equal_group_units(self):
        self.assertEqual(study.reference([tuple('aaa')]*3, False), 0)
        self.assertEqual(study.reference([tuple(w) for w in ('aaa', 'aao', 'aay')], True), 1)
        one = dict(group='one', inventory='0', observed=dict(near=True, far=True))
        two = dict(group='two', inventory='1', observed=dict(near=False, far=False))
        a, b = [study.analyze([one, two, two, two], audit, 0) for audit in (False, True)]
        study.base.near(a, b, 'owned equal group')
        self.assertEqual(a['bootstrap']['summary']['mean'], 0)
        self.assertEqual(a['bootstrap']['summary']['pooled'], -.5)

    def test_reconciled_mixed_lengths_and_closed_scope(self):
        frame = [dict(source_index=1, locus='owned.1', page='owned', group='owned',
                      fold=0, line='aaa aao aaa chch ooo')]
        rows, _ = study.base.project(frame, False)
        events = rows[0].pop('events')
        digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
        rows[0].update(events=len(events), event_sha256=digest)
        old, cases = study.prior.prepare(frame, {'rows': rows}, False, lambda: None)
        old['scored'] = [dict(entry, near=near, far=far, target=target, observed=dict(near=1, far=0),
                              expected={k: [.1, .2, .3] for k in study.LAGS})
                         for entry, far, near, target in cases]
        a, b = [study.prepare(frame, old, audit, lambda: None) for audit in (False, True)]
        self.assertEqual(a, b)
        self.assertEqual(a['support']['mutable'], 1)
        self.assertFalse(a['support']['passes'])
        self.assertEqual(a['rows'][0]['bin_size'], 4)
        self.assertEqual(a['rows'][0]['inventory'], '1/2')
        self.assertEqual(study.totals(a['rows'])['near']['remainder'], '1/2')
        self.assertEqual(study.totals(a['rows'])['far']['remainder'], '-1/2')
        old['scored'][0]['target'] = tuple('ooo')
        with self.assertRaises(AssertionError):
            study.prepare(frame, old, True, lambda: None)

    def test_frozen_decision(self):
        pos = dict(mean=.04, low=.01, high=.08)
        neg = dict(mean=-.04, low=-.08, high=-.01)
        small = dict(mean=0, low=-.03, high=.03)
        for choice, result in ((pos, 'EXCESS_AFTER_INVENTORY'), (neg, 'DEFICIT_AFTER_INVENTORY'),
                               (small, 'WITHIN_INVENTORY_MARGIN')):
            self.assertEqual(study.decide(dict(ZL=choice, IT=choice)), result)
        self.assertEqual(study.decide(dict(ZL=pos, IT=neg)), 'UNRESOLVED')
        self.assertEqual(study.decide({}), 'UNASSESSABLE_INVENTORY_ORDER_SUPPORT')


if __name__ == '__main__':
    unittest.main()
