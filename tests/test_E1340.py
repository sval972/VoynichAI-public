from fractions import Fraction
import unittest

from tools import E1340 as study


class LagTests(unittest.TestCase):
    def test_same_target_context_and_no_equal_donor(self):
        words = ["a", "b", "a", "a", "a", "zz"]
        rows = [dict(words=words, fold=f, group=str(f)) for f in range(5)]
        producer, p = study.select(rows, False, lambda: None)
        auditor, a = study.select(rows, True, lambda: None)
        study.base.near(p, a)
        self.assertEqual(set(producer), set(auditor))
        for k in producer:
            study.base.near([list(x) for x in producer[k]], [list(x) for x in auditor[k]])
        self.assertEqual([p[k] for k in ("triples", "equal_length", "equal_donors",
                                         "observed_near", "observed_far")], [20, 15, 5, 5, 5])
        table = study.prior.train(rows, False)[0]
        self.assertAlmostEqual(p["expected_far"], 5*float(
            study.prior.exact_mass(["a"], "b", table) + study.prior.exact_mass(["b"], "a", table)))

    def test_gate_and_paired_difference(self):
        keys = [(1, 1, i) for i in range(4)]
        cell = {k: [(str(i), int(i % 2 == 0), .2, int(i % 2 != 0), .3)
                    for i in range(25)] for k in keys}
        selected, ready = study.support(dict.fromkeys(study.VIEWS, cell))
        self.assertEqual(selected, keys)
        self.assertTrue(all(r["passes"] for r in ready.values()))
        self.assertFalse(any(r["passes"] for r in study.support(
            dict.fromkeys(study.VIEWS, {k: cell[k] for k in keys[:3]}))[1].values()))
        groups = study.aggregate(cell, selected)
        values = {e: study.previous.paired(dict.fromkeys(study.reuse.VIEWS, g), 9, False)
                  for e, g in groups.items()}
        view = study.reuse.VIEWS[0]
        self.assertAlmostEqual(values["near_minus_far"]["summaries"][view]["mean"], float(Fraction(7, 50)))
        for near, far, delta in zip(*(values[e]["draws"][view] for e in study.ENDPOINTS), strict=True):
            self.assertAlmostEqual(near-far, delta)

    def test_both_claims_require_historical_equivalence_and_both_native_readings(self):
        up = dict(mean=.03, low=.02, high=.04)
        zero = dict(mean=0., low=-.009, high=.009)
        d = {e: dict.fromkeys(study.VIEWS, zero) for e in study.ENDPOINTS}
        for v in study.reuse.VIEWS:
            d["near"][v] = d["near_minus_far"][v] = up
        self.assertEqual(study.decide(d), "ADJACENCY_SPECIFIC_HISTORICAL_CONTRAST")
        for v in study.reuse.VIEWS:
            d["far"][v] = up
        self.assertEqual(study.decide(d), "HISTORICAL_CONTRAST_EXTENDS_TWO_BACK")
        d["far"][study.historical.FORMS[0]] = up
        self.assertEqual(study.decide(d), "UNRESOLVED")
        self.assertEqual(study.decide({}), "UNASSESSABLE_LAG_OVERLAP")
