from math import log2
import unittest

from tools import E1293 as study


class MatchedVariantGainTests(unittest.TestCase):
    def test_score_archive_and_cost_bin(self):
        o0, o12, e0, e12, n = 1, 2, .1, 1.2, 6
        row = dict(observed=[o0, o12], expected=[e0, e12],
                   scores=dict(base=0., exact=log2((n+o0)/(n+e0)),
                               variant=log2((n+o12)/(n+e12)),
                               both=log2((n+o0+o12)/(n+e0+e12))))
        cell, residual = study.score(row, 3, n)
        self.assertEqual(cell, (3, 1, 10))
        self.assertAlmostEqual(residual, row['scores']['both']-row['scores']['exact'])
        row['scores']['both'] += .0001
        with self.assertRaises(AssertionError):
            study.score(row, 3, n)

    def test_frozen_common_mass_with_oversize_exclusion(self):
        a, b = (3, 0, 0), (4, 0, 0)
        rows = {r: [('g1', a, .2), ('g2', a, .2), ('g1', b, .2), ('g2', b, .2)] for r in study.READINGS}
        rows['ZL_EVA'].append(('g1', None, .8))
        rows['dipl'].append(('g1', b, .2))
        data = {r: study.aggregate(rs, False)[0] for r, rs in rows.items()}
        result, common, weights = study.select(data, rows)
        self.assertFalse(result['support']['passes'])
        self.assertEqual(result['support']['readings']['ZL_EVA']['over_cap'], 1)
        self.assertEqual(common, [a, b])
        self.assertAlmostEqual(weights.sum(), 1.)
        self.assertEqual(weights[0], weights[1])

    def test_paired_weights_and_audit(self):
        a = (3, 0, 0)
        rows = {r: [('g1', a, .3), ('g2', a, .2)] for r in study.READINGS}
        records = []
        for audit in (False, True):
            data, groups = {}, {}
            for r, rs in rows.items():
                data[r], groups[r] = study.aggregate(rs, audit)
            result, common, weights = study.select(data, rows)
            summaries = study.evaluate(result, data, groups, common, weights, audit)
            records.append((result, summaries))
            self.assertEqual(result['draws']['ZL_EVA_facs'], result['draws']['IT_EVA_dipl'])
            self.assertEqual(study.decide(summaries), 'UNRESOLVED')
        for a, b in zip(*records, strict=True):
            study.base.near(a, b, 'owned support and uncertainty')

    def test_decisions(self):
        self.assertEqual(study.decide({}), 'UNASSESSABLE_VARIANT_OVERLAP')
        for values, outcome in (((.03, .01, .05), 'NATIVE_RESIDUAL'),
                                ((-.03, -.05, -.01), 'HISTORICAL_RESIDUAL'),
                                ((0., -.02, .02), 'SIMILAR_AT_MARGIN')):
            self.assertEqual(study.decide({'example': dict(zip(('mean', 'low', 'high'), values))}), outcome)


if __name__ == '__main__':
    unittest.main()
