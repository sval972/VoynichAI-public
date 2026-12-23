import hashlib
from itertools import product
import json
import unittest

import numpy as np

from tools import E1286 as study


class MatchedIncidenceTests(unittest.TestCase):
    def test_both_recurrences_match_exhaustive_probabilities(self):
        rng = np.random.default_rng(1286)
        full = rng.dirichlet([1, 2, 3], size=(4, 4))
        age3 = rng.dirichlet([3, 2, 1], size=(3, 3))
        hazard = rng.uniform(.12, .83, size=full.shape)
        model = (None, full, {3: age3}, hazard)
        for n in (1, 2, 3, 4, 5):
            donor = tuple(i % 3 for i in range(n))
            weights = tuple(study.factors(model, n, cap=5))
            for context in (0, 1, 2):
                masses = np.zeros(n+1)
                for word in product(range(3), repeat=n):
                    history = (context, 3, *word)
                    probability = 1.
                    for age in range(1, n+1):
                        cell = history[age-1:age+2]
                        emission = (age3 if age == 3 else full)[cell]
                        stop = 1. if age == 5 else hazard[cell]
                        probability *= emission * (stop if age == n else 1-stop)
                    masses[sum(a != b for a, b in zip(donor, word))] += probability
                expected = np.pad(masses, (0, max(0, 3-len(masses))))[:3] / masses.sum()
                for calculate in (study.forward, study.backward):
                    np.testing.assert_allclose(calculate(donor, context, weights), expected,
                                               rtol=1e-13, atol=1e-15)

    def test_preparation_keeps_exact_repeats_and_identity_donors(self):
        frame = [dict(source_index=1, locus='owned.1', page='owned', group='owned',
                      fold=0, line='aaa aaa aaa ooo ooo ooo chch chch chch')]
        rows, excluded = study.base.project(frame, False)
        self.assertFalse(excluded)
        events = rows[0].pop('events')
        digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
        rows[0].update(events=len(events), event_sha256=digest)
        prepared = [study.prepare(frame, {'rows': rows}, audit, lambda: None) for audit in (False, True)]
        self.assertEqual(*prepared)
        result, cases = prepared[0]
        self.assertEqual(result['support']['dispositions'],
                         {'ELIGIBLE': 4, 'DIFFERENT_LENGTH': 2, 'TOO_SHORT': 1})
        self.assertFalse(result['support']['passes'])
        self.assertEqual(cases[0][1:], (tuple('aaa'),) * 3)

    def test_decision_and_receipt_keep_exact_scope(self):
        near = dict(mean=.02, low=.001, high=.03)
        far = dict(mean=-.02, low=-.03, high=-.001)
        self.assertEqual(study.decide(dict(ZL=near, IT=near)), 'NEAR_EXCESS')
        self.assertEqual(study.decide(dict(ZL=far, IT=far)), 'FAR_EXCESS')
        self.assertEqual(study.decide(dict(ZL=near, IT=far)), 'UNRESOLVED')
        outcome = study.decide({})
        self.assertEqual(outcome, 'UNASSESSABLE_INCIDENCE_SUPPORT')
        packet = dict(outcome=outcome, results={'ZL': {'support': {}}}, summaries={})
        receipt = study.prior.receipt(packet, True, {}, [], 0)
        self.assertEqual(receipt['status'], 'AUDIT_PASS')
        self.assertEqual(receipt['outcome'], outcome)

    def test_both_scorers_on_native_archive_shapes(self):
        v = len(study.base.UNITS)
        shape = (v+1, v+1, v)
        tables = np.full((3, *shape), 1/v).tolist()
        visits = np.zeros(shape, dtype=int).tolist()
        old_fold = dict(groups=[], visits=visits, stops=visits, tables=tables)
        n_ages = len(study.spaces.position.AGES)
        age_fold = dict(groups=[], counts=np.zeros((n_ages, v, v, v), dtype=int).tolist())
        original = {'folds': {str(i): old_fold for i in range(5)}}
        aged = {'fits': {str(i): age_fold for i in range(5)}}
        entry = dict(fold=0, group='owned', length=3)
        cases = [(entry, tuple('aaa'), tuple('aao'), tuple('aaa'))]
        producer, auditor = {}, {}
        study.evaluate(producer, cases, original, aged, False, 0, lambda: None)
        study.evaluate(auditor, cases, original, aged, True, 0, lambda: None)
        study.base.near(producer, auditor, 'owned score')
        row = producer['scored'][0]
        self.assertEqual(row['observed'], {'near': 1, 'far': 0})
        np.testing.assert_allclose(row['expected']['near'], row['expected']['far'])
        self.assertAlmostEqual(row['delta'], 1.)


if __name__ == '__main__':
    unittest.main()
